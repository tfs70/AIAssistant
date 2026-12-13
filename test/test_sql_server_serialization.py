from datetime import datetime, timezone

from data_contracts.models import (
    AccessContext, ApprovalDecision, ApprovalRecord, ApprovalStatus,
    ClarificationRecord, ClarificationResolution, ClarificationStatus,
    ConversationStateRecord, ConversationStateStatus, TaskStateRecord, TaskStatus,
)
from storage.sql_server._serialization import (
    approval_from_payload, clarification_from_payload,
    conversation_state_from_payload, task_state_from_payload, to_payload,
)


def test_conversation_state_round_trip():
    now = datetime.now(timezone.utc)
    state = ConversationStateRecord(
        conversation_id="conversation-1",
        company_id="company-1",
        user_id="user-1",
        domain_id="distribution",
        status=ConversationStateStatus.PROCESSING,
        phase="execution",
        version=3,
        updated_at=now,
        slots={"vendor_id": 12},
        missing_slots=("date_from",),
    )

    restored = conversation_state_from_payload(to_payload(state))

    assert restored == state


def test_task_state_round_trip():
    now = datetime.now(timezone.utc)
    task = TaskStateRecord(
        task_id="task-1",
        conversation_id="conversation-1",
        turn_id="turn-1",
        company_id="company-1",
        user_id="user-1",
        status=TaskStatus.RUNNING,
        version=2,
        created_at=now,
        updated_at=now,
        action_states=({"action_id": "action-1", "status": "completed"},),
        result_references=("message-2",),
    )

    assert task_state_from_payload(to_payload(task)) == task


def test_clarification_round_trip_with_resolution():
    now = datetime.now(timezone.utc)
    clarification = ClarificationRecord(
        clarification_id="clarification-1",
        conversation_id="conversation-1",
        turn_id="turn-1",
        company_id="company-1",
        user_id="user-1",
        question="کدام تأمین‌کننده؟",
        slot="vendor_id",
        status=ClarificationStatus.RESOLVED,
        version=2,
        created_at=now,
        resolution=ClarificationResolution(
            values={"vendor_id": 10},
            answered_by_message_id="message-3",
            resolved_at=now,
        ),
    )

    assert clarification_from_payload(to_payload(clarification)) == clarification


def test_approval_round_trip_with_decision():
    now = datetime.now(timezone.utc)
    approval = ApprovalRecord(
        approval_id="approval-1",
        conversation_id="conversation-1",
        task_id="task-1",
        company_id="company-1",
        user_id="user-1",
        plan_id="plan-1",
        plan_hash="sha256:abc",
        status=ApprovalStatus.APPROVED,
        version=2,
        created_at=now,
        expires_at=now,
        decision=ApprovalDecision.APPROVE,
        decided_at=now,
        decided_by_user_id="user-1",
    )

    assert approval_from_payload(to_payload(approval)) == approval
