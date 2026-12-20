"""Opt-in live SQL Server integration tests for the Idempotency Ledger."""

import asyncio
import os
from datetime import datetime, timezone
from uuid import uuid4

import pytest
from dotenv import load_dotenv

load_dotenv()

from data_contracts.errors import RepositoryConflictError, RepositoryNotFoundError
from data_contracts.models import AccessContext, IdempotencyRecord, IdempotencyStatus
from storage.sql_server.connection import create_sql_server_pool
from storage.sql_server.idempotency_ledger_repository import (
    SqlServerIdempotencyLedgerRepository,
)


@pytest.mark.skipif(
    not os.getenv("PERSIS_AI_SQLSERVER_DSN"),
    reason="Set PERSIS_AI_SQLSERVER_DSN to run live SQL Server integration tests.",
)
def test_live_sql_server_idempotency_ledger_and_concurrency():
    asyncio.run(_run_live_ledger_checks())


async def _run_live_ledger_checks():
    pool = await create_sql_server_pool(
        dsn=os.environ["PERSIS_AI_SQLSERVER_DSN"], minsize=1, maxsize=6
    )
    company_id = f"it-company-{uuid4()}"
    user_id = f"it-user-{uuid4()}"
    other_access = AccessContext(company_id=company_id, user_id=f"it-other-{uuid4()}")
    access = AccessContext(company_id=company_id, user_id=user_id)
    conversation_id = str(uuid4())
    now = datetime.now(timezone.utc)
    repository = SqlServerIdempotencyLedgerRepository(pool)

    def make_record(message_id, key, payload_hash="sha256:integration"):
        return IdempotencyRecord(
            company_id=company_id,
            user_id=user_id,
            conversation_id=conversation_id,
            message_id=message_id,
            idempotency_key=key,
            payload_hash=payload_hash,
            status=IdempotencyStatus.PENDING,
            created_at=now,
            updated_at=now,
        )

    first = make_record(str(uuid4()), f"key-{uuid4()}")
    concurrent = make_record(str(uuid4()), f"key-{uuid4()}")
    try:
        assert await repository.reserve(first, access) == first
        assert await repository.reserve(first, access) == first

        completed = await repository.mark_completed(
            first.conversation_id, first.message_id, access
        )
        assert completed.status is IdempotencyStatus.COMPLETED
        assert await repository.mark_completed(
            first.conversation_id, first.message_id, access
        ) == completed

        with pytest.raises(RepositoryNotFoundError):
            await repository.mark_completed(
                first.conversation_id, first.message_id, other_access
            )

        outcomes = await asyncio.gather(
            repository.reserve(concurrent, access),
            repository.reserve(concurrent, access),
            return_exceptions=True,
        )
        assert outcomes == [concurrent, concurrent]

        conflicting = make_record(
            str(uuid4()), concurrent.idempotency_key, "sha256:different"
        )
        with pytest.raises(RepositoryConflictError):
            await repository.reserve(conflicting, access)

        race_key = f"race-{uuid4()}"
        race_candidates = [
            make_record(str(uuid4()), race_key, "sha256:race-a"),
            make_record(str(uuid4()), race_key, "sha256:race-b"),
        ]
        race_outcomes = await asyncio.gather(
            *(repository.reserve(item, access) for item in race_candidates),
            return_exceptions=True,
        )
        assert sum(isinstance(item, IdempotencyRecord) for item in race_outcomes) == 1
        assert sum(isinstance(item, RepositoryConflictError) for item in race_outcomes) == 1

    finally:
        try:
            async with pool.acquire() as connection:
                async with connection.cursor() as cursor:
                    await cursor.execute(
                        """
                        DELETE FROM dbo.IdempotencyLedger
                        WHERE CompanyId = ? AND UserId = ? AND ConversationId = ?
                        """,
                        (company_id, user_id, conversation_id),
                    )
                await connection.commit()
        finally:
            pool.close()
            await pool.wait_closed()
