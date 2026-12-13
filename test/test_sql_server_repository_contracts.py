import asyncio
from datetime import datetime, timezone

import pytest

from data_contracts.errors import RepositoryValidationError
from data_contracts.models import (
    AccessContext, ConversationStateRecord, ConversationStateStatus,
)
from storage.sql_server._base import sql_datetime
from storage.sql_server.conversation_state_repository import (
    SqlServerConversationStateRepository,
)


class FakeCursor:
    def __init__(self):
        self.query = None
        self.parameters = None

    async def __aenter__(self):
        return self

    async def __aexit__(self, exc_type, exc, traceback):
        return False

    async def execute(self, query, parameters):
        self.query = query
        self.parameters = parameters

    async def fetchone(self):
        return ("conversation-1",)


class FakeConnection:
    def __init__(self):
        self.fake_cursor = FakeCursor()
        self.committed = False

    async def __aenter__(self):
        return self

    async def __aexit__(self, exc_type, exc, traceback):
        return False

    def cursor(self):
        return self.fake_cursor

    async def commit(self):
        self.committed = True

    async def rollback(self):
        pass


class FakeAcquire:
    def __init__(self, connection):
        self.connection = connection

    async def __aenter__(self):
        return self.connection

    async def __aexit__(self, exc_type, exc, traceback):
        return False


class FakePool:
    def __init__(self):
        self.connection = FakeConnection()

    def acquire(self):
        return FakeAcquire(self.connection)


def make_state(version=2):
    now = datetime.now(timezone.utc)
    return ConversationStateRecord(
        conversation_id="conversation-1",
        company_id="company-1",
        user_id="user-1",
        domain_id="distribution",
        status=ConversationStateStatus.PROCESSING,
        phase="routing",
        version=version,
        updated_at=now,
    )


def test_state_update_uses_owner_and_expected_version_in_sql_predicate():
    pool = FakePool()
    repository = SqlServerConversationStateRepository(pool)
    context = AccessContext(company_id="company-1", user_id="user-1")
    state = make_state()

    result = asyncio.run(repository.update_state(state, context, expected_version=1))

    assert result == state
    assert "CompanyId = ?" in pool.connection.fake_cursor.query
    assert "UserId = ?" in pool.connection.fake_cursor.query
    assert "Version = ?" in pool.connection.fake_cursor.query
    assert pool.connection.fake_cursor.parameters[-3:] == (
        "company-1", "user-1", 1
    )
    assert pool.connection.committed is True


def test_state_update_rejects_record_owned_by_another_user_before_sql():
    pool = FakePool()
    repository = SqlServerConversationStateRepository(pool)
    context = AccessContext(company_id="company-1", user_id="user-1")
    state = make_state()
    state = ConversationStateRecord(
        **{**state.__dict__, "user_id": "user-2"}
    )

    with pytest.raises(RepositoryValidationError):
        asyncio.run(repository.update_state(state, context, expected_version=1))

    assert pool.connection.fake_cursor.query is None


def test_sql_datetime_converts_aware_timestamp_to_naive_utc():
    value = datetime(2026, 1, 1, 12, 0, tzinfo=timezone.utc)

    result = sql_datetime(value)

    assert result == datetime(2026, 1, 1, 12, 0)
    assert result.tzinfo is None
