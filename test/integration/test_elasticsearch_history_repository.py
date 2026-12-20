import asyncio
import os
import sys
import uuid
from datetime import datetime, timezone

import pytest
from dotenv import load_dotenv

load_dotenv()

from data_contracts.errors import RepositoryConflictError
from data_contracts.models import (
    AccessContext,
    ConversationRecord,
    ConversationStatus,
    HistorySearchMode,
    MessageRecord,
    MessageRole,
)
from storage.elasticsearch.connection import create_elasticsearch_client
from storage.elasticsearch.history_repository import (
    ElasticsearchConversationHistoryRepository,
)


TEST_ELASTICSEARCH_URL = os.getenv("PERSIS_AI_ELASTICSEARCH_TEST_URL")
TEST_ELASTICSEARCH_USERNAME = os.getenv("PERSIS_AI_ELASTICSEARCH_TEST_USERNAME")
TEST_ELASTICSEARCH_PASSWORD = os.getenv("PERSIS_AI_ELASTICSEARCH_TEST_PASSWORD")

pytestmark = pytest.mark.skipif(
    not TEST_ELASTICSEARCH_URL,
    reason=(
        "Set PERSIS_AI_ELASTICSEARCH_TEST_URL in .env to run live "
        "Elasticsearch integration tests."
    ),
)


def test_live_elasticsearch_history_isolation_and_idempotency():
    asyncio.run(_run_live_history_checks())


async def _run_live_history_checks():
    if not TEST_ELASTICSEARCH_USERNAME or not TEST_ELASTICSEARCH_PASSWORD:
        raise RuntimeError(
            "Elasticsearch integration tests require "
            "PERSIS_AI_ELASTICSEARCH_TEST_USERNAME and "
            "PERSIS_AI_ELASTICSEARCH_TEST_PASSWORD in .env."
        )

    # Integration tests must never inherit the application's general Elasticsearch
    # credentials or TLS setting. They use only the dedicated test account and verify TLS.
    client = create_elasticsearch_client(
        url=TEST_ELASTICSEARCH_URL,
        username=TEST_ELASTICSEARCH_USERNAME,
        password=TEST_ELASTICSEARCH_PASSWORD,
        verify_certs=False,
        use_environment=False,
    )
    suffix = uuid.uuid4().hex
    conversation_index = f"persis-ai-test-conversations-{suffix}"
    message_index = f"persis-ai-test-messages-{suffix}"
    repository = ElasticsearchConversationHistoryRepository(
        client,
        conversation_index=conversation_index,
        message_index=message_index,
    )
    now = datetime.now(timezone.utc)
    access = AccessContext(company_id=f"company-{suffix}", user_id=f"user-{suffix}")
    other_user = AccessContext(company_id=access.company_id, user_id=f"other-{suffix}")
    conversation = ConversationRecord(
        conversation_id=f"conversation-{suffix}",
        company_id=access.company_id,
        user_id=access.user_id,
        status=ConversationStatus.ACTIVE,
        created_at=now,
        updated_at=now,
    )
    message = MessageRecord(
        message_id=f"message-{suffix}",
        conversation_id=conversation.conversation_id,
        turn_id=f"turn-{suffix}",
        company_id=access.company_id,
        user_id=access.user_id,
        sequence_no=1,
        role=MessageRole.USER,
        content="نمایش گزارش فروش ماه جاری",
        created_at=now,
        correlation_id=f"correlation-{suffix}",
    )

    indices_created = False
    try:
        await repository.create_indices()
        indices_created = True
        await repository.create_conversation(conversation, access)
        await repository.append_message(message, access, f"idempotency-{suffix}")
        retry = await repository.append_message(message, access, f"idempotency-{suffix}")

        assert retry == message
        assert await repository.get_conversation(conversation.conversation_id, other_user) is None
        assert await repository.get_messages(conversation.conversation_id, other_user, 10) == []

        results = await repository.search_messages(
            "گزارش فروش", access, 10, mode=HistorySearchMode.LEXICAL
        )
        assert len(results) == 1
        assert results[0].message.message_id == message.message_id

        changed = MessageRecord(
            message_id=f"message-changed-{suffix}",
            conversation_id=conversation.conversation_id,
            turn_id=message.turn_id,
            company_id=access.company_id,
            user_id=access.user_id,
            sequence_no=2,
            role=MessageRole.USER,
            content="متن متفاوت",
            created_at=now,
            correlation_id=message.correlation_id,
        )
        with pytest.raises(RepositoryConflictError):
            await repository.append_message(changed, access, f"idempotency-{suffix}")
    finally:
        active_error = sys.exc_info()[0] is not None
        cleanup_error = None
        if indices_created:
            for index_name in (conversation_index, message_index):
                try:
                    await client.indices.delete(
                        index=index_name, ignore_unavailable=True
                    )
                except Exception as exc:
                    cleanup_error = cleanup_error or exc

        try:
            await client.close()
        except Exception as exc:
            cleanup_error = cleanup_error or exc

        if cleanup_error is not None and not active_error:
            raise cleanup_error
