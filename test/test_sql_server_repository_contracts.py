import asyncio
from datetime import datetime, timezone

import pytest

from data_contracts.errors import (
    RepositoryConflictError,
    RepositoryValidationError,
)
from data_contracts.models import (
    AccessContext,
    ApprovalDecision,
    ApprovalRecord,
    ApprovalStatus,
    ClarificationRecord,
    ClarificationResolution,
    ClarificationStatus,
    ConversationStateRecord,
    ConversationStateStatus,
    TaskStateRecord,
    TaskStatus,
)
from storage.sql_server._base import sql_datetime
from storage.sql_server._serialization import to_payload
from storage.sql_server.approval_repository import SqlServerApprovalRepository
from storage.sql_server.clarification_repository import SqlServerClarificationRepository
from storage.sql_server.conversation_state_repository import (
    SqlServerConversationStateRepository,
)
from storage.sql_server.task_state_repository import SqlServerTaskStateRepository


class FakeCursor:
    def __init__(self, fetchone_results=()):
        self.query = None
        self.parameters = None
        self.queries = []
        self.fetchone_results = list(fetchone_results)
        self.rowcount = 1

    async def __aenter__(self):
        return self

    async def __aexit__(self, exc_type, exc, traceback):
        return False

    async def execute(self, query, parameters):
        self.query = query
        self.parameters = parameters
        self.queries.append((query, parameters))

    async def fetchone(self):
        if self.fetchone_results:
            return self.fetchone_results.pop(0)
        return None


class FakeConnection:
    def __init__(self, fetchone_results=()):
        self.fake_cursor = FakeCursor(fetchone_results)
        self.committed = 0
        self.rolled_back = 0

    async def __aenter__(self):
        return self

    async def __aexit__(self, exc_type, exc, traceback):
        return False

    def cursor(self):
        return self.fake_cursor

    async def commit(self):
        self.committed += 1

    async def rollback(self):
        self.rolled_back += 1


class FakeAcquire:
    def __init__(self, connection):
        self.connection = connection

    async def __aenter__(self):
        return self.connection

    async def __aexit__(self, exc_type, exc, traceback):
        return False


class FakePool:
    def __init__(self, fetchone_results=()):
        self.connection = FakeConnection(fetchone_results)

    def acquire(self):
        return FakeAcquire(self.connection)


NOW = datetime(2026, 1, 1, 12, 0, tzinfo=timezone.utc)
ACCESS = AccessContext(company_id="company-1", user_id="user-1")


def make_conversation_state(version=2, user_id="user-1"):
    return ConversationStateRecord(
        conversation_id="conversation-1",
        company_id="company-1",
        user_id=user_id,
        domain_id="distribution",
        status=ConversationStateStatus.PROCESSING,
        phase="routing",
        version=version,
        updated_at=NOW,
    )


def make_task(version=2, user_id="user-1"):
    return TaskStateRecord(
        task_id="task-1",
        conversation_id="conversation-1",
        turn_id="turn-1",
        company_id="company-1",
        user_id=user_id,
        status=TaskStatus.RUNNING,
        version=version,
        created_at=NOW,
        updated_at=NOW,
    )


def make_clarification(version=1, user_id="user-1"):
    return ClarificationRecord(
        clarification_id="clarification-1",
        conversation_id="conversation-1",
        turn_id="turn-1",
        company_id="company-1",
        user_id=user_id,
        question="کدام تأمین‌کننده؟",
        slot="vendor_id",
        status=ClarificationStatus.PENDING,
        version=version,
        created_at=NOW,
    )


def make_approval(version=1, user_id="user-1"):
    return ApprovalRecord(
        approval_id="approval-1",
        conversation_id="conversation-1",
        task_id="task-1",
        company_id="company-1",
        user_id=user_id,
        plan_id="plan-1",
        plan_hash="sha256:plan",
        status=ApprovalStatus.PENDING,
        version=version,
        created_at=NOW,
        expires_at=NOW,
    )


def test_state_update_uses_owner_and_expected_version_in_sql_predicate():
    pool = FakePool([("conversation-1",)])
    repository = SqlServerConversationStateRepository(pool)

    result = asyncio.run(repository.update_state(make_conversation_state(), ACCESS, 1))

    assert result.version == 2
    query, parameters = pool.connection.fake_cursor.queries[-1]
    assert "CompanyId = ?" in query
    assert "UserId = ?" in query
    assert "Version = ?" in query
    assert parameters[-3:] == ("company-1", "user-1", 1)
    assert pool.connection.committed == 1


def test_task_update_uses_owner_and_expected_version_in_sql_predicate():
    pool = FakePool([("task-1",)])
    repository = SqlServerTaskStateRepository(pool)

    result = asyncio.run(repository.update_task(make_task(), ACCESS, 1))

    assert result.version == 2
    query, parameters = pool.connection.fake_cursor.queries[-1]
    assert "CompanyId = ?" in query
    assert "UserId = ?" in query
    assert "Version = ?" in query
    assert parameters[-3:] == ("company-1", "user-1", 1)


def test_clarification_resolution_uses_pending_status_and_compare_and_swap():
    current = make_clarification()
    pool = FakePool([ (to_payload(current),), ("clarification-1",) ])
    repository = SqlServerClarificationRepository(pool)
    resolution = ClarificationResolution(
        values={"vendor_id": 10},
        answered_by_message_id="message-2",
        resolved_at=NOW,
    )

    result = asyncio.run(
        repository.resolve_clarification("clarification-1", resolution, ACCESS, 1)
    )

    assert result.status is ClarificationStatus.RESOLVED
    assert result.version == 2
    query, parameters = pool.connection.fake_cursor.queries[-1]
    assert "Status = ?" in query
    assert "Version = ?" in query
    assert parameters[-2:] == ("pending", 1)


def test_approval_resolution_is_bound_to_owner_version_and_plan_hash():
    current = make_approval()
    pool = FakePool([ (to_payload(current),), ("approval-1",) ])
    repository = SqlServerApprovalRepository(pool)

    result = asyncio.run(
        repository.resolve_approval("approval-1", ApprovalDecision.APPROVE, ACCESS, 1)
    )

    assert result.status is ApprovalStatus.APPROVED
    assert result.version == 2
    assert result.decided_by_user_id == ACCESS.user_id
    query, parameters = pool.connection.fake_cursor.queries[-1]
    assert "CompanyId = ?" in query
    assert "UserId = ?" in query
    assert "Version = ?" in query
    assert "PlanHash = ?" in query
    assert parameters[-1] == "sha256:plan"


@pytest.mark.parametrize(
    "repository_factory,record_factory,method_name",
    [
        (SqlServerConversationStateRepository, make_conversation_state, "create_state"),
        (SqlServerTaskStateRepository, make_task, "create_task"),
        (SqlServerClarificationRepository, make_clarification, "create_clarification"),
        (SqlServerApprovalRepository, make_approval, "create_approval"),
    ],
)
def test_all_state_repositories_reject_wrong_owner_before_sql(
    repository_factory, record_factory, method_name
):
    pool = FakePool()
    repository = repository_factory(pool)
    record = record_factory(user_id="user-2")

    with pytest.raises(RepositoryValidationError):
        asyncio.run(getattr(repository, method_name)(record, ACCESS))

    assert pool.connection.fake_cursor.query is None


@pytest.mark.parametrize(
    "repository_factory,record_factory,method_name,record_id",
    [
        (SqlServerConversationStateRepository, make_conversation_state, "update_state", "conversation-1"),
        (SqlServerTaskStateRepository, make_task, "update_task", "task-1"),
    ],
)
def test_state_and_task_compare_and_swap_reject_stale_update(
    repository_factory, record_factory, method_name, record_id
):
    existing = record_factory(version=1)
    pool = FakePool([None, (to_payload(existing),)])
    repository = repository_factory(pool)

    with pytest.raises(RepositoryConflictError):
        asyncio.run(getattr(repository, method_name)(record_factory(), ACCESS, 1))


def test_clarification_compare_and_swap_rejects_concurrent_resolution():
    current = make_clarification()
    pool = FakePool([ (to_payload(current),), None ])
    repository = SqlServerClarificationRepository(pool)
    resolution = ClarificationResolution(
        values={"vendor_id": 10},
        answered_by_message_id="message-2",
        resolved_at=NOW,
    )

    with pytest.raises(RepositoryConflictError):
        asyncio.run(
            repository.resolve_clarification("clarification-1", resolution, ACCESS, 1)
        )


def test_approval_compare_and_swap_rejects_concurrent_resolution():
    current = make_approval()
    pool = FakePool([ (to_payload(current),), None ])
    repository = SqlServerApprovalRepository(pool)

    with pytest.raises(RepositoryConflictError):
        asyncio.run(
            repository.resolve_approval("approval-1", ApprovalDecision.REJECT, ACCESS, 1)
        )


def test_sql_datetime_converts_aware_timestamp_to_naive_utc():
    value = datetime(2026, 1, 1, 12, 0, tzinfo=timezone.utc)

    result = sql_datetime(value)

    assert result == datetime(2026, 1, 1, 12, 0)
    assert result.tzinfo is None
