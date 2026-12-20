"""Fake-SQL tests and shared contract checks for the SQL Server ledger adapter."""

import asyncio
from datetime import datetime, timezone

import pytest

from data_contracts.errors import RepositoryConflictError
from data_contracts.models import (
    AccessContext,
    IdempotencyRecord,
    IdempotencyStatus,
)
from storage.sql_server.idempotency_ledger_repository import (
    SqlServerIdempotencyLedgerRepository,
)
from test.contracts.idempotency_ledger_repository_contract import (
    IdempotencyLedgerRepositoryContract,
)


class FakeSqlError(Exception):
    pass


class FakeLedgerDatabase:
    def __init__(self):
        self.rows = []
        self.lock = asyncio.Lock()


class FakeCursor:
    def __init__(self, database):
        self.database = database
        self.fetchone_result = None
        self.rowcount = 0

    async def __aenter__(self):
        return self

    async def __aexit__(self, exc_type, exc, traceback):
        return False

    async def execute(self, query, parameters):
        normalized = " ".join(query.split()).upper()
        async with self.database.lock:
            if normalized.startswith("INSERT INTO DBO.IDEMPOTENCYLEDGER"):
                (
                    company_id, user_id, conversation_id, message_id,
                    idempotency_key, payload_hash, status, created_at, updated_at,
                ) = parameters
                duplicate = any(
                    row["company_id"] == company_id
                    and row["user_id"] == user_id
                    and row["conversation_id"] == conversation_id
                    and (
                        row["message_id"] == message_id
                        or row["idempotency_key"] == idempotency_key
                    )
                    for row in self.database.rows
                )
                if duplicate:
                    raise FakeSqlError("SQL Server error 2627: unique constraint violation")
                row = {
                    "company_id": company_id, "user_id": user_id,
                    "conversation_id": conversation_id, "message_id": message_id,
                    "idempotency_key": idempotency_key, "payload_hash": payload_hash,
                    "status": status, "created_at": created_at, "updated_at": updated_at,
                }
                self.database.rows.append(row)
                self.fetchone_result = self._as_tuple(row)
                self.rowcount = 1
                return

            if normalized.startswith("SELECT TOP (1)"):
                company_id, user_id, conversation_id, message_id, idempotency_key = parameters[:5]
                matches = [
                    row for row in self.database.rows
                    if row["company_id"] == company_id
                    and row["user_id"] == user_id
                    and row["conversation_id"] == conversation_id
                    and (
                        row["message_id"] == message_id
                        or row["idempotency_key"] == idempotency_key
                    )
                ]
                if matches:
                    self.fetchone_result = self._as_tuple(matches[0]) + (len(matches),)
                self.rowcount = 0
                return

            if normalized.startswith("UPDATE DBO.IDEMPOTENCYLEDGER"):
                status, pending_status, updated_at, conversation_id, message_id, company_id, user_id = parameters
                row = next((
                    item for item in self.database.rows
                    if item["conversation_id"] == conversation_id
                    and item["message_id"] == message_id
                    and item["company_id"] == company_id
                    and item["user_id"] == user_id
                ), None)
                if row is not None:
                    if row["status"] == pending_status:
                        row["updated_at"] = updated_at
                    row["status"] = status
                    self.fetchone_result = self._as_tuple(row)
                    self.rowcount = 1
                return

            if normalized.startswith("SELECT COMPANYID"):
                conversation_id, message_id, company_id, user_id = parameters
                row = next((
                    item for item in self.database.rows
                    if item["conversation_id"] == conversation_id
                    and item["message_id"] == message_id
                    and item["company_id"] == company_id
                    and item["user_id"] == user_id
                ), None)
                if row is not None:
                    self.fetchone_result = self._as_tuple(row)
                self.rowcount = 0
                return

            raise AssertionError(f"Unexpected SQL statement: {query}")

    async def fetchone(self):
        return self.fetchone_result

    @staticmethod
    def _as_tuple(row):
        return (
            row["company_id"], row["user_id"], row["conversation_id"],
            row["message_id"], row["idempotency_key"], row["payload_hash"],
            row["status"], row["created_at"], row["updated_at"],
        )


class FakeConnection:
    def __init__(self, database):
        self.fake_cursor = FakeCursor(database)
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
    def __init__(self):
        self.database = FakeLedgerDatabase()
        self.connections = []

    def acquire(self):
        connection = FakeConnection(self.database)
        self.connections.append(connection)
        return FakeAcquire(connection)


NOW = datetime(2026, 12, 20, 10, 0, tzinfo=timezone.utc)
ACCESS = AccessContext(company_id="company-1", user_id="user-1")


def make_record(
    company_id="company-1",
    user_id="user-1",
    conversation_id="conversation-1",
    message_id="message-1",
    idempotency_key="key-1",
    payload_hash="sha256:payload",
):
    return IdempotencyRecord(
        company_id=company_id,
        user_id=user_id,
        conversation_id=conversation_id,
        message_id=message_id,
        idempotency_key=idempotency_key,
        payload_hash=payload_hash,
        status=IdempotencyStatus.PENDING,
        created_at=NOW,
        updated_at=NOW,
    )


@pytest.fixture
def idempotency_ledger_repository():
    return SqlServerIdempotencyLedgerRepository(FakePool())


@pytest.fixture
def access_context():
    return ACCESS


@pytest.fixture
def idempotency_record_factory():
    return make_record


class TestSqlServerIdempotencyLedgerRepository(IdempotencyLedgerRepositoryContract):
    pass


def test_reserve_persists_only_metadata_and_scopes_both_unique_keys():
    pool = FakePool()
    repository = SqlServerIdempotencyLedgerRepository(pool)
    record = make_record()

    result = asyncio.run(repository.reserve(record, ACCESS))

    assert result == record
    assert len(pool.database.rows) == 1
    stored = pool.database.rows[0]
    assert "content" not in stored
    assert stored["company_id"] == ACCESS.company_id
    assert stored["user_id"] == ACCESS.user_id
    assert stored["conversation_id"] == record.conversation_id
    assert stored["message_id"] == record.message_id
    assert stored["idempotency_key"] == record.idempotency_key


def test_reused_key_with_different_message_id_conflicts():
    repository = SqlServerIdempotencyLedgerRepository(FakePool())
    record = make_record()
    asyncio.run(repository.reserve(record, ACCESS))

    with pytest.raises(RepositoryConflictError):
        asyncio.run(repository.reserve(make_record(message_id="message-2"), ACCESS))


def test_reused_message_id_with_different_key_conflicts():
    repository = SqlServerIdempotencyLedgerRepository(FakePool())
    record = make_record()
    asyncio.run(repository.reserve(record, ACCESS))

    with pytest.raises(RepositoryConflictError):
        asyncio.run(repository.reserve(make_record(idempotency_key="key-2"), ACCESS))
