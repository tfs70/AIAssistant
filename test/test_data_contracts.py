from dataclasses import FrozenInstanceError
from datetime import datetime, timezone

import pytest

from application.context import RequestContext

from data_contracts.errors import RepositoryConflictError, RepositoryNotFoundError
from data_contracts.models import (
    AccessContext,
    ConversationRecord,
    ConversationStatus,
    ApprovalDecision,
    ApprovalStatus,
    ClarificationResolution,
    ClarificationStatus,
    ConversationStateRecord,
    ConversationStateStatus,
    HistorySearchMode,
    MessageRecord,
    MessageRole,
    MessageSearchResult,
    TaskStatus,
)


def test_access_context_is_immutable_and_contains_both_ownership_dimensions():
    context = AccessContext(company_id="company-1", user_id="user-1")

    assert context.company_id == "company-1"
    assert context.user_id == "user-1"

    with pytest.raises(FrozenInstanceError):
        context.user_id = "user-2"


def test_request_context_keeps_application_metadata_out_of_access_context():
    access = AccessContext(company_id="company-1", user_id="user-1")
    request = RequestContext(
        access_context=access,
        correlation_id="correlation-1",
        domain_id="distribution",
    )

    assert request.access_context is access
    assert request.correlation_id == "correlation-1"
    assert request.domain_id == "distribution"
    assert not hasattr(access, "correlation_id")
    assert not hasattr(access, "domain_id")


def test_history_search_contract_has_explicit_modes_and_ranked_result():
    now = datetime.now(timezone.utc)
    message = MessageRecord(
        message_id="message-1",
        conversation_id="conversation-1",
        turn_id="turn-1",
        company_id="company-1",
        user_id="user-1",
        sequence_no=1,
        role=MessageRole.USER,
        content="فروش ماه قبل چقدر بود؟",
        created_at=now,
        correlation_id="correlation-1",
    )
    hit = MessageSearchResult(message=message, score=0.91, matched_text="فروش ماه قبل")

    assert HistorySearchMode.HYBRID.value == "hybrid"
    assert hit.message.message_id == "message-1"
    assert hit.score == 0.91
    assert hit.matched_text == "فروش ماه قبل"


def test_conversation_metadata_has_optimistic_version():
    now = datetime.now(timezone.utc)
    conversation = ConversationRecord(
        conversation_id="conversation-1",
        company_id="company-1",
        user_id="user-1",
        status=ConversationStatus.ACTIVE,
        created_at=now,
        updated_at=now,
    )

    assert conversation.version == 1


def test_conversation_state_has_typed_status_and_optimistic_version():
    now = datetime.now(timezone.utc)
    state = ConversationStateRecord(
        conversation_id="conversation-1",
        company_id="company-1",
        user_id="user-1",
        domain_id="distribution",
        status=ConversationStateStatus.PROCESSING,
        phase="routing",
        version=1,
        updated_at=now,
    )

    assert state.status is ConversationStateStatus.PROCESSING
    assert state.version == 1
    assert state.next_sequence_no == 1


def test_task_status_is_a_closed_contract_value():
    assert TaskStatus.WAITING_APPROVAL.value == "waiting_approval"
    assert TaskStatus.PARTIALLY_COMPLETED.value == "partially_completed"


def test_clarification_resolution_keeps_provenance():
    now = datetime.now(timezone.utc)
    resolution = ClarificationResolution(
        values={"vendor_name": "شرکت نمونه"},
        answered_by_message_id="message-1",
        resolved_at=now,
    )

    assert resolution.answered_by_message_id == "message-1"
    assert resolution.values["vendor_name"] == "شرکت نمونه"
    assert ClarificationStatus.PENDING.value == "pending"


def test_approval_decision_is_explicit_and_not_a_boolean():
    assert ApprovalDecision.APPROVE.value == "approve"
    assert ApprovalDecision.REJECT.value == "reject"
    assert ApprovalStatus.PENDING.value == "pending"


def test_repository_errors_are_stable_types():
    assert issubclass(RepositoryConflictError, Exception)
    assert issubclass(RepositoryNotFoundError, Exception)
