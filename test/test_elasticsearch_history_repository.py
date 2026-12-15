import asyncio
from datetime import datetime, timezone

import pytest

from data_contracts.errors import (
    RepositoryConflictError,
    RepositoryValidationError,
)
from data_contracts.models import (
    AccessContext,
    ConversationRecord,
    ConversationStatus,
    HistorySearchMode,
    MessageRecord,
    MessageRole,
)
from storage.elasticsearch.history_repository import (
    ElasticsearchConversationHistoryRepository,
)


NOW = datetime(2026, 12, 14, 10, 0, tzinfo=timezone.utc)
ACCESS = AccessContext(company_id="company-1", user_id="user-1")


class FakeIndices:
    def __init__(self):
        self.created = {}
    async def exists(self, index):
        return index in self.created
    async def create(self, index, **body):
        self.created[index] = body


class FakeElasticsearch:
    def __init__(self):
        self.indices = FakeIndices()
        self.documents = {}
        self.last_search = None

    async def create(self, index, id, document, **kwargs):
        self.last_create = {"index": index, "id": id, "document": document, **kwargs}
        key = (index, id)
        if key in self.documents:
            raise FakeApiError(409)
        self.documents[key] = dict(document)

    async def get(self, index, id):
        return {"_source": self.documents[(index, id)]}

    async def search(self, index, query, size=10, **kwargs):
        self.last_search = {"index": index, "query": query, "size": size, **kwargs}
        hits = []
        for (doc_index, doc_id), source in self.documents.items():
            if doc_index != index or not _matches(source, query):
                continue
            hits.append({
                "_id": doc_id,
                "_source": source,
                "_score": 1.0,
                "_seq_no": 0,
                "_primary_term": 1,
                "highlight": {"content": [source["content"][:100]]} if "content" in source else {},
            })
        return {"hits": {"hits": hits[:size]}}

    async def update(self, index, id, if_seq_no, if_primary_term, doc):
        self.documents[(index, id)].update(doc)


class FakeApiError(Exception):
    def __init__(self, status_code):
        self.status_code = status_code


def _matches(source, query):
    if "bool" not in query:
        return True
    body = query["bool"]
    for clause in body.get("filter", []):
        if "term" in clause:
            field, value = next(iter(clause["term"].items()))
            if source.get(field) != value:
                return False
        elif "terms" in clause:
            field, values = next(iter(clause["terms"].items()))
            if source.get(field) not in values:
                return False
    return True


def make_conversation(user_id="user-1"):
    return ConversationRecord(
        conversation_id="conversation-1",
        company_id="company-1",
        user_id=user_id,
        status=ConversationStatus.ACTIVE,
        created_at=NOW,
        updated_at=NOW,
    )


def make_message(message_id="message-1", user_id="user-1"):
    return MessageRecord(
        message_id=message_id,
        conversation_id="conversation-1",
        turn_id="turn-1",
        company_id="company-1",
        user_id=user_id,
        sequence_no=1,
        role=MessageRole.USER,
        content="سلام، گزارش فروش ماه جاری را نشان بده.",
        created_at=NOW,
        correlation_id="correlation-1",
    )


def test_create_indices_uses_separate_history_indices():
    client = FakeElasticsearch()
    repository = ElasticsearchConversationHistoryRepository(client)

    asyncio.run(repository.create_indices())

    assert set(client.indices.created) == {
        "persis-ai-conversations-v1",
        "persis-ai-messages-v1",
    }
    assert "embedding" in client.indices.created["persis-ai-messages-v1"]["mappings"]["properties"]


def test_create_and_get_conversation_are_owner_scoped():
    client = FakeElasticsearch()
    repository = ElasticsearchConversationHistoryRepository(client)
    asyncio.run(repository.create_indices())
    asyncio.run(repository.create_conversation(make_conversation(), ACCESS))

    assert asyncio.run(repository.get_conversation("conversation-1", ACCESS)) == make_conversation()
    other_user = AccessContext(company_id="company-1", user_id="user-2")
    assert asyncio.run(repository.get_conversation("conversation-1", other_user)) is None


def test_create_conversation_waits_until_document_is_searchable():
    client = FakeElasticsearch()
    repository = ElasticsearchConversationHistoryRepository(client)

    asyncio.run(repository.create_conversation(make_conversation(), ACCESS))

    assert client.last_create["refresh"] == "wait_for"


def test_repository_rejects_record_owner_mismatch_before_write():
    client = FakeElasticsearch()
    repository = ElasticsearchConversationHistoryRepository(client)

    with pytest.raises(RepositoryValidationError):
        asyncio.run(repository.create_conversation(make_conversation(user_id="user-2"), ACCESS))

    assert client.documents == {}


def test_append_message_is_idempotent_for_same_key_and_payload():
    client = FakeElasticsearch()
    repository = ElasticsearchConversationHistoryRepository(client)
    asyncio.run(repository.create_indices())
    asyncio.run(repository.create_conversation(make_conversation(), ACCESS))
    message = make_message()

    first = asyncio.run(repository.append_message(message, ACCESS, "turn-1:user"))
    retry = asyncio.run(repository.append_message(message, ACCESS, "turn-1:user"))

    assert first == message
    assert retry == message
    message_docs = [
        value for (index, _), value in client.documents.items()
        if index == "persis-ai-messages-v1"
    ]
    assert len(message_docs) == 1


def test_append_message_rejects_idempotency_key_payload_mismatch():
    client = FakeElasticsearch()
    repository = ElasticsearchConversationHistoryRepository(client)
    asyncio.run(repository.create_indices())
    asyncio.run(repository.create_conversation(make_conversation(), ACCESS))
    asyncio.run(repository.append_message(make_message(), ACCESS, "same-key"))

    changed = make_message(message_id="message-2")
    with pytest.raises(RepositoryConflictError):
        asyncio.run(repository.append_message(changed, ACCESS, "same-key"))


def test_append_message_rejects_existing_message_id_with_another_key():
    client = FakeElasticsearch()
    repository = ElasticsearchConversationHistoryRepository(client)
    asyncio.run(repository.create_indices())
    asyncio.run(repository.create_conversation(make_conversation(), ACCESS))
    asyncio.run(repository.append_message(make_message(), ACCESS, "first-key"))

    with pytest.raises(RepositoryConflictError):
        asyncio.run(repository.append_message(make_message(), ACCESS, "second-key"))


def test_search_messages_applies_owner_filters_in_elasticsearch_query():
    client = FakeElasticsearch()
    repository = ElasticsearchConversationHistoryRepository(client)
    asyncio.run(repository.create_indices())
    asyncio.run(repository.create_conversation(make_conversation(), ACCESS))
    asyncio.run(repository.append_message(make_message(), ACCESS, "key-1"))

    results = asyncio.run(repository.search_messages(
        "گزارش فروش", ACCESS, 10, mode=HistorySearchMode.LEXICAL
    ))

    assert len(results) == 1
    filters = client.last_search["query"]["bool"]["filter"]
    assert {"term": {"company_id": "company-1"}} in filters
    assert {"term": {"user_id": "user-1"}} in filters


def test_semantic_search_requires_an_embedding_provider():
    client = FakeElasticsearch()
    repository = ElasticsearchConversationHistoryRepository(client)

    with pytest.raises(RepositoryValidationError):
        asyncio.run(repository.search_messages(
            "فروش", ACCESS, 10, mode=HistorySearchMode.SEMANTIC
        ))


from test.contracts.history_repository_contract import HistoryRepositoryContract


@pytest.fixture
def access_context():
    return ACCESS


@pytest.fixture
def message_factory():
    return make_message


@pytest.fixture
def history_repository():
    client = FakeElasticsearch()
    repository = ElasticsearchConversationHistoryRepository(client)
    asyncio.run(repository.create_indices())
    asyncio.run(repository.create_conversation(make_conversation(), ACCESS))
    return repository


class TestElasticsearchConversationHistoryContract(HistoryRepositoryContract):
    """Run the shared History contract against the Elasticsearch adapter."""
