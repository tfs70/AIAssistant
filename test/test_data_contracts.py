from dataclasses import FrozenInstanceError
from datetime import datetime, timezone

import pytest

from data_contracts.models import (
    AccessContext, ConversationRecord, ConversationStatus, MemoryRecord,
    MemoryStatus, MessageRecord, MessageRole,
)


def test_access_context_is_immutable_and_contains_both_ownership_dimensions():
    context = AccessContext(company_id="company-1", user_id="user-1")

    assert context.company_id == "company-1"
    assert context.user_id == "user-1"

    with pytest.raises(FrozenInstanceError):
        context.user_id = "user-2"


def test_conversation_record_keeps_company_and_user_ownership():
    now = datetime.now(timezone.utc)
    conversation = ConversationRecord(
        conversation_id="conversation-1",
        company_id="company-1",
        user_id="user-1",
        status=ConversationStatus.ACTIVE,
        created_at=now,
        updated_at=now,
    )

    assert conversation.company_id == "company-1"
    assert conversation.user_id == "user-1"
    assert conversation.schema_version == "1"


def test_message_record_has_stable_ids_and_ordering():
    now = datetime.now(timezone.utc)
    message = MessageRecord(
        message_id="message-1",
        conversation_id="conversation-1",
        turn_id="turn-1",
        company_id="company-1",
        user_id="user-1",
        sequence_no=1,
        role=MessageRole.USER,
        content="سلام",
        created_at=now,
        correlation_id="correlation-1",
    )

    assert message.message_id == "message-1"
    assert message.sequence_no == 1
    assert message.role is MessageRole.USER


def test_memory_record_has_provenance_and_lifecycle():
    now = datetime.now(timezone.utc)
    memory = MemoryRecord(
        memory_id="memory-1",
        company_id="company-1",
        user_id="user-1",
        memory_type="preference",
        fact="پاسخ‌ها فارسی باشند",
        normalized_key="response_language",
        source_message_ids=("message-1",),
        confidence=0.98,
        status=MemoryStatus.ACTIVE,
        created_at=now,
        updated_at=now,
    )

    assert memory.source_message_ids == ("message-1",)
    assert memory.confidence == 0.98
    assert memory.status is MemoryStatus.ACTIVE
