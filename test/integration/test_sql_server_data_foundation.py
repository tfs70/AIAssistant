"""Opt-in live SQL Server integration tests for the Stage 2 state repositories.

Set PERSIS_AI_SQLSERVER_DSN to a dedicated test database after applying
sql/001_data_foundation.sql. This test creates uniquely named records and
deletes only those records in its cleanup block.
"""

import asyncio
import os
from dataclasses import replace
from datetime import datetime, timezone
from uuid import uuid4

import pytest

from data_contracts.errors import RepositoryConflictError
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
from storage.sql_server.approval_repository import SqlServerApprovalRepository
from storage.sql_server.clarification_repository import SqlServerClarificationRepository
from storage.sql_server.connection import create_sql_server_pool
from storage.sql_server.conversation_state_repository import (
    SqlServerConversationStateRepository,
)
from storage.sql_server.task_state_repository import SqlServerTaskStateRepository


@pytest.mark.skipif(
    not os.getenv("PERSIS_AI_SQLSERVER_DSN"),
    reason="Set PERSIS_AI_SQLSERVER_DSN to run live SQL Server integration tests.",
)
def test_live_sql_server_state_repositories_and_concurrency():
    asyncio.run(_run_live_repository_checks())


async def _run_live_repository_checks():
    dsn = os.environ["PERSIS_AI_SQLSERVER_DSN"]
    pool = await create_sql_server_pool(dsn=dsn, minsize=1, maxsize=6)
    company_id = f"it-company-{uuid4()}"
    user_id = f"it-user-{uuid4()}"
    other_user_id = f"it-other-{uuid4()}"
    conversation_id = str(uuid4())
    concurrent_conversation_id = str(uuid4())
    task_id = str(uuid4())
    clarification_id = str(uuid4())
    approval_id = str(uuid4())
    now = datetime.now(timezone.utc)
    access = AccessContext(company_id=company_id, user_id=user_id)
    other_access = AccessContext(company_id=company_id, user_id=other_user_id)

    conversation_repo = SqlServerConversationStateRepository(pool)
    task_repo = SqlServerTaskStateRepository(pool)
    clarification_repo = SqlServerClarificationRepository(pool)
    approval_repo = SqlServerApprovalRepository(pool)

    try:
        state = ConversationStateRecord(
            conversation_id=conversation_id,
            company_id=company_id,
            user_id=user_id,
            domain_id="distribution",
            status=ConversationStateStatus.IDLE,
            phase="created",
            version=1,
            updated_at=now,
        )
        await conversation_repo.create_state(state, access)
        assert await conversation_repo.get_state(conversation_id, access) == state
        assert await conversation_repo.get_state(conversation_id, other_access) is None

        updated_state = replace(
            state,
            status=ConversationStateStatus.PROCESSING,
            phase="routing",
            version=2,
            updated_at=datetime.now(timezone.utc),
        )
        assert await conversation_repo.update_state(updated_state, access, 1) == updated_state

        task = TaskStateRecord(
            task_id=task_id,
            conversation_id=conversation_id,
            turn_id=str(uuid4()),
            company_id=company_id,
            user_id=user_id,
            status=TaskStatus.CREATED,
            version=1,
            created_at=now,
            updated_at=now,
        )
        await task_repo.create_task(task, access)
        assert await task_repo.get_task(task_id, access) == task
        assert await task_repo.get_task(task_id, other_access) is None
        updated_task = replace(
            task, status=TaskStatus.COMPLETED, version=2,
            updated_at=datetime.now(timezone.utc),
        )
        assert await task_repo.update_task(updated_task, access, 1) == updated_task

        clarification = ClarificationRecord(
            clarification_id=clarification_id,
            conversation_id=conversation_id,
            turn_id=task.turn_id,
            company_id=company_id,
            user_id=user_id,
            question="Which vendor?",
            slot="vendor_id",
            status=ClarificationStatus.PENDING,
            version=1,
            created_at=now,
        )
        await clarification_repo.create_clarification(clarification, access)
        assert await clarification_repo.get_pending_clarification(
            conversation_id, access
        ) == clarification
        resolution = ClarificationResolution(
            values={"vendor_id": 42},
            answered_by_message_id=str(uuid4()),
            resolved_at=datetime.now(timezone.utc),
        )
        resolved = await clarification_repo.resolve_clarification(
            clarification_id, resolution, access, 1
        )
        assert resolved.status is ClarificationStatus.RESOLVED
        assert resolved.version == 2

        approval = ApprovalRecord(
            approval_id=approval_id,
            conversation_id=conversation_id,
            task_id=task_id,
            company_id=company_id,
            user_id=user_id,
            plan_id=str(uuid4()),
            plan_hash="sha256:integration-test",
            status=ApprovalStatus.PENDING,
            version=1,
            created_at=now,
            expires_at=now.replace(year=now.year + 1),
        )
        await approval_repo.create_approval(approval, access)
        assert await approval_repo.get_approval(approval_id, access) == approval
        assert await approval_repo.get_approval(approval_id, other_access) is None
        resolved_approval = await approval_repo.resolve_approval(
            approval_id, ApprovalDecision.APPROVE, access, 1
        )
        assert resolved_approval.status is ApprovalStatus.APPROVED
        assert resolved_approval.version == 2
        assert resolved_approval.decided_by_user_id == user_id

        # Two writers use the same expected version; exactly one may win.
        concurrent_state = replace(
            state,
            conversation_id=concurrent_conversation_id,
            phase="initial",
        )
        await conversation_repo.create_state(concurrent_state, access)
        candidates = [
            replace(
                concurrent_state,
                phase="writer-a",
                version=2,
                updated_at=datetime.now(timezone.utc),
            ),
            replace(
                concurrent_state,
                phase="writer-b",
                version=2,
                updated_at=datetime.now(timezone.utc),
            ),
        ]
        outcomes = await asyncio.gather(
            *(conversation_repo.update_state(candidate, access, 1) for candidate in candidates),
            return_exceptions=True,
        )
        successes = [item for item in outcomes if isinstance(item, ConversationStateRecord)]
        conflicts = [item for item in outcomes if isinstance(item, RepositoryConflictError)]
        assert len(successes) == 1
        assert len(conflicts) == 1
        persisted = await conversation_repo.get_state(concurrent_conversation_id, access)
        assert persisted.version == 2
        assert persisted.phase in {"writer-a", "writer-b"}

    finally:
        try:
            async with pool.acquire() as connection:
                async with connection.cursor() as cursor:
                    await cursor.execute(
                        "IF OBJECT_ID(N'dbo.Approvals', N'U') IS NOT NULL "
                        "DELETE FROM dbo.Approvals WHERE ApprovalId = ?",
                        (approval_id,),
                    )
                    await cursor.execute(
                        "IF OBJECT_ID(N'dbo.Clarifications', N'U') IS NOT NULL "
                        "DELETE FROM dbo.Clarifications WHERE ClarificationId = ?",
                        (clarification_id,),
                    )
                    await cursor.execute(
                        "IF OBJECT_ID(N'dbo.TaskStates', N'U') IS NOT NULL "
                        "DELETE FROM dbo.TaskStates WHERE TaskId = ?",
                        (task_id,),
                    )
                    await cursor.execute(
                        "IF OBJECT_ID(N'dbo.ConversationStates', N'U') IS NOT NULL "
                        "DELETE FROM dbo.ConversationStates WHERE ConversationId IN (?, ?)",
                        (conversation_id, concurrent_conversation_id),
                    )
                await connection.commit()
        finally:
            pool.close()
            await pool.wait_closed()
