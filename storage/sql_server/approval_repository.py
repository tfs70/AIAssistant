"""SQL Server adapter for Approval State."""

from dataclasses import replace
from datetime import datetime, timezone
from typing import Optional

from data_contracts.errors import (
    RepositoryConflictError, RepositoryNotFoundError, RepositoryValidationError,
)
from data_contracts.models import (
    AccessContext, ApprovalDecision, ApprovalRecord, ApprovalStatus,
)
from data_contracts.repositories import ApprovalRepository
from storage.sql_server._base import (
    SqlServerRepositoryBase, is_unique_violation, validate_initial_version,
    validate_owner,
    sql_datetime,
)
from storage.sql_server._serialization import approval_from_payload, to_payload


class SqlServerApprovalRepository(SqlServerRepositoryBase, ApprovalRepository):
    async def create_approval(self, approval: ApprovalRecord, access_context: AccessContext) -> None:
        validate_owner(approval, access_context)
        validate_initial_version(approval)
        if approval.status is not ApprovalStatus.PENDING:
            raise RepositoryValidationError("New approval must be pending.")
        if not approval.plan_hash.strip():
            raise RepositoryValidationError("Approval must reference a plan hash.")
        try:
            await self._execute(
                """
                INSERT INTO dbo.Approvals
                    (ApprovalId, ConversationId, TaskId, CompanyId, UserId,
                     PlanHash, Status, Version, CreatedAt, ExpiresAt, PayloadJson)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    approval.approval_id, approval.conversation_id, approval.task_id,
                    approval.company_id, approval.user_id, approval.plan_hash,
                    approval.status.value, approval.version, sql_datetime(approval.created_at),
                    sql_datetime(approval.expires_at), to_payload(approval),
                ),
            )
        except Exception as exc:
            if is_unique_violation(exc):
                raise RepositoryConflictError("Approval already exists.") from exc
            raise

    async def get_approval(
        self, approval_id: str, access_context: AccessContext
    ) -> Optional[ApprovalRecord]:
        row = await self._fetchone(
            """
            SELECT PayloadJson FROM dbo.Approvals
            WHERE ApprovalId = ? AND CompanyId = ? AND UserId = ?
            """,
            (approval_id, access_context.company_id, access_context.user_id),
        )
        return approval_from_payload(row[0]) if row else None

    async def resolve_approval(
        self, approval_id: str, decision: ApprovalDecision,
        access_context: AccessContext, expected_version: int,
    ) -> ApprovalRecord:
        current = await self.get_approval(approval_id, access_context)
        if current is None:
            raise RepositoryNotFoundError("Approval was not found.")
        if current.version != expected_version or current.status is not ApprovalStatus.PENDING:
            raise RepositoryConflictError("Approval is stale or no longer pending.")

        updated = replace(
            current,
            status=(
                ApprovalStatus.APPROVED if decision is ApprovalDecision.APPROVE
                else ApprovalStatus.REJECTED
            ),
            decision=decision,
            version=expected_version + 1,
            decided_at=datetime.now(timezone.utc),
            decided_by_user_id=access_context.user_id,
        )
        row = await self._execute_fetchone(
            """
            UPDATE dbo.Approvals
            SET Status = ?, Version = ?, PayloadJson = ?
            OUTPUT INSERTED.ApprovalId
            WHERE ApprovalId = ? AND CompanyId = ? AND UserId = ?
              AND Status = ? AND Version = ? AND PlanHash = ?
            """,
            (
                updated.status.value, updated.version, to_payload(updated),
                approval_id, access_context.company_id, access_context.user_id,
                ApprovalStatus.PENDING.value, expected_version, current.plan_hash,
            ),
        )
        if row is None:
            raise RepositoryConflictError("Approval was resolved concurrently.")
        return updated
