"""Elasticsearch adapter for Conversation and append-only Message history."""

import hashlib
import json
from datetime import datetime, timezone
from typing import Any, Callable, Mapping, Optional, Sequence

from data_contracts.errors import (
    RepositoryConflictError,
    RepositoryError,
    RepositoryNotFoundError,
    RepositoryValidationError,
)
from data_contracts.models import (
    AccessContext,
    ConversationRecord,
    ConversationStatus,
    HistorySearchMode,
    MessageRecord,
    MessageRole,
    MessageSearchResult,
)


def _iso(value: Optional[datetime]) -> Optional[str]:
    if value is None:
        return None
    if value.tzinfo is None:
        value = value.replace(tzinfo=timezone.utc)
    return value.astimezone(timezone.utc).isoformat()


def _datetime(value: Optional[str]) -> Optional[datetime]:
    if value is None:
        return None
    parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
    return parsed if parsed.tzinfo else parsed.replace(tzinfo=timezone.utc)


def _json_value(value: Any) -> Any:
    if isinstance(value, datetime):
        return _iso(value)
    if hasattr(value, "value"):
        return value.value
    if isinstance(value, Mapping):
        return {str(key): _json_value(item) for key, item in value.items()}
    if isinstance(value, (tuple, list)):
        return [_json_value(item) for item in value]
    return value


def _conversation_document(record: ConversationRecord) -> dict[str, Any]:
    return {
        "conversation_id": record.conversation_id,
        "company_id": record.company_id,
        "user_id": record.user_id,
        "status": record.status.value,
        "created_at": _iso(record.created_at),
        "updated_at": _iso(record.updated_at),
        "title": record.title,
        "last_message_at": _iso(record.last_message_at),
        "schema_version": record.schema_version,
        "version": record.version,
    }


def _conversation_record(source: Mapping[str, Any]) -> ConversationRecord:
    return ConversationRecord(
        conversation_id=source["conversation_id"],
        company_id=source["company_id"],
        user_id=source["user_id"],
        status=ConversationStatus(source["status"]),
        created_at=_datetime(source["created_at"]),
        updated_at=_datetime(source["updated_at"]),
        title=source.get("title"),
        last_message_at=_datetime(source.get("last_message_at")),
        schema_version=source.get("schema_version", "1"),
        version=int(source.get("version", 1)),
    )


def _message_document(record: MessageRecord, idempotency_key: str) -> dict[str, Any]:
    return {
        "message_id": record.message_id,
        "conversation_id": record.conversation_id,
        "turn_id": record.turn_id,
        "company_id": record.company_id,
        "user_id": record.user_id,
        "sequence_no": record.sequence_no,
        "role": record.role.value,
        "content": record.content,
        "created_at": _iso(record.created_at),
        "correlation_id": record.correlation_id,
        "content_type": record.content_type,
        "status": record.status,
        "metadata": _json_value(record.metadata),
        "schema_version": record.schema_version,
        "idempotency_key": idempotency_key,
    }


def _message_record(source: Mapping[str, Any]) -> MessageRecord:
    return MessageRecord(
        message_id=source["message_id"],
        conversation_id=source["conversation_id"],
        turn_id=source["turn_id"],
        company_id=source["company_id"],
        user_id=source["user_id"],
        sequence_no=int(source["sequence_no"]),
        role=MessageRole(source["role"]),
        content=source["content"],
        created_at=_datetime(source["created_at"]),
        correlation_id=source["correlation_id"],
        content_type=source.get("content_type", "text"),
        status=source.get("status", "complete"),
        metadata=source.get("metadata") or {},
        schema_version=source.get("schema_version", "1"),
    )


def _stable_id(*parts: str) -> str:
    raw = "\x1f".join(parts).encode("utf-8")
    return hashlib.sha256(raw).hexdigest()


class ElasticsearchConversationHistoryRepository:
    """History repository. Ownership is always part of Elasticsearch queries."""

    def __init__(
        self,
        client: Any,
        conversation_index: str = "persis-ai-conversations-v1",
        message_index: str = "persis-ai-messages-v1",
        max_limit: int = 200,
        embed_text: Optional[Callable[[str], Any]] = None,
        vector_dimensions: int = 1024,
    ):
        self._client = client
        self._conversation_index = conversation_index
        self._message_index = message_index
        self._max_limit = max_limit
        self._embed_text = embed_text
        self._vector_dimensions = vector_dimensions

    async def create_indices(self) -> None:
        """Create versioned History indices only; Memory and Knowledge are separate."""
        conversation_mapping = {
            "mappings": {
                "dynamic": "strict",
                "properties": {
                    "conversation_id": {"type": "keyword"},
                    "company_id": {"type": "keyword"},
                    "user_id": {"type": "keyword"},
                    "status": {"type": "keyword"},
                    "created_at": {"type": "date"},
                    "updated_at": {"type": "date"},
                    "last_message_at": {"type": "date"},
                    "title": {"type": "text", "fields": {"keyword": {"type": "keyword"}}},
                    "schema_version": {"type": "keyword"},
                    "version": {"type": "integer"},
                },
            }
        }
        message_mapping = {
            "mappings": {
                "dynamic": "strict",
                "properties": {
                    "message_id": {"type": "keyword"},
                    "conversation_id": {"type": "keyword"},
                    "turn_id": {"type": "keyword"},
                    "company_id": {"type": "keyword"},
                    "user_id": {"type": "keyword"},
                    "sequence_no": {"type": "long"},
                    "role": {"type": "keyword"},
                    "content": {"type": "text"},
                    "created_at": {"type": "date"},
                    "correlation_id": {"type": "keyword"},
                    "content_type": {"type": "keyword"},
                    "status": {"type": "keyword"},
                    "metadata": {"type": "object", "enabled": False},
                    "schema_version": {"type": "keyword"},
                    "idempotency_key": {"type": "keyword"},
                    "embedding": {
                        "type": "dense_vector",
                        "dims": self._vector_dimensions,
                        "index": True,
                        "similarity": "cosine",
                    },
                },
            }
        }
        if not await self._client.indices.exists(index=self._conversation_index):
            await self._client.indices.create(
                index=self._conversation_index, **conversation_mapping
            )
        if not await self._client.indices.exists(index=self._message_index):
            await self._client.indices.create(
                index=self._message_index, **message_mapping
            )

    def _validate_owner(self, record: Any, access_context: AccessContext) -> None:
        if (
            record.company_id != access_context.company_id
            or record.user_id != access_context.user_id
        ):
            raise RepositoryValidationError(
                "Record ownership does not match the trusted access context."
            )

    def _validate_limit(self, limit: int) -> None:
        if limit <= 0 or limit > self._max_limit:
            raise RepositoryValidationError(
                f"Limit must be between 1 and {self._max_limit}."
            )

    async def _search_one(self, index: str, query: dict[str, Any]) -> Optional[dict[str, Any]]:
        response = await self._client.search(index=index, query=query, size=1)
        hits = response.get("hits", {}).get("hits", [])
        return hits[0] if hits else None

    async def create_conversation(
        self, conversation: ConversationRecord, access_context: AccessContext
    ) -> None:
        self._validate_owner(conversation, access_context)
        try:
            await self._client.create(
                index=self._conversation_index,
                id=conversation.conversation_id,
                document=_conversation_document(conversation),
            )
        except Exception as exc:
            if getattr(exc, "status_code", None) == 409:
                raise RepositoryConflictError("Conversation already exists.") from exc
            raise RepositoryError("Elasticsearch conversation create failed.") from exc

    async def get_conversation(
        self, conversation_id: str, access_context: AccessContext
    ) -> Optional[ConversationRecord]:
        query = {"bool": {"filter": [
            {"term": {"conversation_id": conversation_id}},
            {"term": {"company_id": access_context.company_id}},
            {"term": {"user_id": access_context.user_id}},
        ]}}
        hit = await self._search_one(self._conversation_index, query)
        if not hit:
            return None
        return _conversation_record(hit["_source"])

    async def list_conversations(
        self, access_context: AccessContext, limit: int,
        before_created_at: Optional[datetime] = None,
    ) -> Sequence[ConversationRecord]:
        self._validate_limit(limit)
        filters = [
            {"term": {"company_id": access_context.company_id}},
            {"term": {"user_id": access_context.user_id}},
            {"terms": {"status": [ConversationStatus.ACTIVE.value, ConversationStatus.ARCHIVED.value]}},
        ]
        if before_created_at:
            filters.append({"range": {"created_at": {"lt": _iso(before_created_at)}}})
        response = await self._client.search(
            index=self._conversation_index,
            query={"bool": {"filter": filters}},
            size=limit,
            sort=[{"created_at": "desc"}, {"conversation_id": "asc"}],
        )
        hits = response.get("hits", {}).get("hits", [])
        return [_conversation_record(hit["_source"]) for hit in hits]

    async def update_conversation(
        self, conversation: ConversationRecord, access_context: AccessContext,
        expected_version: int,
    ) -> ConversationRecord:
        self._validate_owner(conversation, access_context)
        if conversation.version != expected_version + 1:
            raise RepositoryValidationError("Conversation version must equal expected_version + 1.")
        hit = await self._search_one(
            self._conversation_index,
            {"bool": {"filter": [
                {"term": {"conversation_id": conversation.conversation_id}},
                {"term": {"company_id": access_context.company_id}},
                {"term": {"user_id": access_context.user_id}},
            ]}},
        )
        if not hit:
            raise RepositoryNotFoundError("Conversation was not found.")
        if int(hit["_source"]["version"]) != expected_version:
            raise RepositoryConflictError("Conversation version is stale.")
        try:
            await self._client.update(
                index=self._conversation_index,
                id=hit["_id"],
                if_seq_no=hit["_seq_no"],
                if_primary_term=hit["_primary_term"],
                doc=_conversation_document(conversation),
            )
        except Exception as exc:
            if getattr(exc, "status_code", None) in (404, 409):
                raise RepositoryConflictError("Conversation changed concurrently.") from exc
            raise RepositoryError("Elasticsearch conversation update failed.") from exc
        return conversation

    async def delete_conversation(
        self, conversation_id: str, access_context: AccessContext,
        expected_version: int,
    ) -> bool:
        hit = await self._search_one(
            self._conversation_index,
            {"bool": {"filter": [
                {"term": {"conversation_id": conversation_id}},
                {"term": {"company_id": access_context.company_id}},
                {"term": {"user_id": access_context.user_id}},
            ]}},
        )
        if not hit:
            return False
        current = _conversation_record(hit["_source"])
        if current.version != expected_version:
            raise RepositoryConflictError("Conversation version is stale.")
        updated = ConversationRecord(
            conversation_id=current.conversation_id,
            company_id=current.company_id,
            user_id=current.user_id,
            status=ConversationStatus.DELETED,
            created_at=current.created_at,
            updated_at=datetime.now(timezone.utc),
            title=current.title,
            last_message_at=current.last_message_at,
            schema_version=current.schema_version,
            version=current.version + 1,
        )
        await self.update_conversation(updated, access_context, expected_version)
        return True

    async def append_message(
        self, message: MessageRecord, access_context: AccessContext, idempotency_key: str
    ) -> MessageRecord:
        self._validate_owner(message, access_context)
        if not idempotency_key or not idempotency_key.strip():
            raise RepositoryValidationError("idempotency_key must not be empty.")
        conversation = await self.get_conversation(message.conversation_id, access_context)
        if not conversation or conversation.status is ConversationStatus.DELETED:
            raise RepositoryNotFoundError("Conversation was not found.")
        document = _message_document(message, idempotency_key)
        if self._embed_text is not None:
            vector = self._embed_text(message.content)
            if hasattr(vector, "__await__"):
                vector = await vector
            if len(vector) != self._vector_dimensions:
                raise RepositoryValidationError(
                    "Message embedding dimension does not match the History index mapping."
                )
            document["embedding"] = vector
        existing_message = await self._search_one(
            self._message_index,
            {"bool": {"filter": [
                {"term": {"message_id": message.message_id}},
                {"term": {"company_id": access_context.company_id}},
                {"term": {"user_id": access_context.user_id}},
                {"term": {"conversation_id": message.conversation_id}},
            ]}},
        )
        if existing_message:
            existing_source = existing_message["_source"]
            if existing_source != document:
                raise RepositoryConflictError(
                    "Message ID was reused with a different idempotency key or payload."
                )
            return _message_record(existing_source)

        document_id = _stable_id(
            access_context.company_id, access_context.user_id,
            message.conversation_id, idempotency_key,
        )
        try:
            await self._client.create(
                index=self._message_index, id=document_id, document=document,
                refresh="wait_for",
            )
            return message
        except Exception as exc:
            if getattr(exc, "status_code", None) != 409:
                raise RepositoryError("Elasticsearch message append failed.") from exc
            existing = await self._client.get(index=self._message_index, id=document_id)
            source = existing["_source"]
            if source.get("message_id") != message.message_id or source != document:
                raise RepositoryConflictError(
                    "Idempotency key was reused with a different message payload."
                ) from exc
            return _message_record(source)

    async def get_messages(
        self, conversation_id: str, access_context: AccessContext, limit: int,
        before_sequence_no: Optional[int] = None,
    ) -> Sequence[MessageRecord]:
        self._validate_limit(limit)
        filters = [
            {"term": {"conversation_id": conversation_id}},
            {"term": {"company_id": access_context.company_id}},
            {"term": {"user_id": access_context.user_id}},
        ]
        conversation = await self.get_conversation(conversation_id, access_context)
        if not conversation or conversation.status is ConversationStatus.DELETED:
            return []
        if before_sequence_no is not None:
            filters.append({"range": {"sequence_no": {"lt": before_sequence_no}}})
        response = await self._client.search(
            index=self._message_index,
            query={"bool": {"filter": filters}},
            size=limit,
            sort=[{"sequence_no": "desc"}],
        )
        hits = response.get("hits", {}).get("hits", [])
        return [_message_record(hit["_source"]) for hit in reversed(hits)]

    async def search_messages(
        self, query: str, access_context: AccessContext, limit: int,
        mode: HistorySearchMode = HistorySearchMode.HYBRID,
        conversation_id: Optional[str] = None,
    ) -> Sequence[MessageSearchResult]:
        if not query or not query.strip():
            raise RepositoryValidationError("Search query must not be empty.")
        try:
            mode = HistorySearchMode(mode)
        except (TypeError, ValueError) as exc:
            raise RepositoryValidationError("Unsupported history search mode.") from exc
        self._validate_limit(limit)
        filters = [
            {"term": {"company_id": access_context.company_id}},
            {"term": {"user_id": access_context.user_id}},
        ]
        if conversation_id:
            filters.append({"term": {"conversation_id": conversation_id}})
        filters.append({"terms": {"status": ["complete", "interrupted"]}})
        filters.append({
            "bool": {"must_not": [
                {"terms": {"conversation_id": await self._deleted_conversation_ids(access_context)}}
            ]}
        })
        filter_query = {"bool": {"filter": filters}}
        lexical_response = None
        if mode in (HistorySearchMode.LEXICAL, HistorySearchMode.HYBRID):
            lexical_response = await self._client.search(
                index=self._message_index,
                query={"bool": {
                    "must": [{"multi_match": {
                        "query": query,
                        "fields": ["content^3"],
                        "type": "best_fields",
                    }}],
                    "filter": filters,
                }},
                size=limit,
                highlight={"fields": {"content": {"number_of_fragments": 1, "fragment_size": 180}}},
            )
        semantic_hits = []
        if mode in (HistorySearchMode.SEMANTIC, HistorySearchMode.HYBRID):
            if self._embed_text is None:
                raise RepositoryValidationError(
                    "Semantic history search requires an embedding provider."
                )
            vector = self._embed_text(query)
            if hasattr(vector, "__await__"):
                vector = await vector
            semantic_response = await self._client.search(
                index=self._message_index,
                knn={
                    "field": "embedding",
                    "query_vector": vector,
                    "k": limit,
                    "num_candidates": max(limit * 5, 50),
                    "filter": filter_query,
                },
                size=limit,
            )
            semantic_hits = semantic_response.get("hits", {}).get("hits", [])
        if mode is HistorySearchMode.LEXICAL:
            hits = lexical_response.get("hits", {}).get("hits", [])
            ranked = [(hit, float(hit.get("_score") or 0.0)) for hit in hits]
        elif mode is HistorySearchMode.SEMANTIC:
            ranked = [
                (hit, float(hit.get("_score") or 0.0)) for hit in semantic_hits
            ]
        else:
            lexical_hits = lexical_response.get("hits", {}).get("hits", [])
            ranks: dict[str, tuple[dict[str, Any], float]] = {}
            for rank, hit in enumerate(lexical_hits, start=1):
                ranks[hit["_id"]] = (hit, 1.0 / (60 + rank))
            for rank, hit in enumerate(semantic_hits, start=1):
                previous = ranks.get(hit["_id"])
                score = 1.0 / (60 + rank) + (previous[1] if previous else 0.0)
                ranks[hit["_id"]] = (hit, score)
            ranked = sorted(ranks.values(), key=lambda item: item[1], reverse=True)[:limit]
        results = []
        for hit, score in ranked:
            source = hit["_source"]
            highlights = hit.get("highlight", {}).get("content", [])
            matched_text = highlights[0] if highlights else None
            results.append(MessageSearchResult(
                message=_message_record(source),
                score=score,
                matched_text=matched_text,
            ))
        return results

    async def _deleted_conversation_ids(self, access_context: AccessContext) -> list[str]:
        response = await self._client.search(
            index=self._conversation_index,
            query={"bool": {"filter": [
                {"term": {"company_id": access_context.company_id}},
                {"term": {"user_id": access_context.user_id}},
                {"term": {"status": ConversationStatus.DELETED.value}},
            ]}},
            size=10000,
            source=["conversation_id"],
        )
        return [
            hit["_source"]["conversation_id"]
            for hit in response.get("hits", {}).get("hits", [])
        ]
