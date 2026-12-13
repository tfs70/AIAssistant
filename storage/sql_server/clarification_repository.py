"""SQL Server adapter for Clarification State."""

from dataclasses import replace
from typing import Optional

from data_contracts.errors import (
    RepositoryConflictError, RepositoryNotFoundError, RepositoryValidationError,
)
from data_contracts.models import (
    AccessContext, ClarificationRecord, ClarificationResolution, ClarificationStatus,
)
from data_contracts.repositories import ClarificationRepository
from storage.sql_server._base import (
    SqlServerRepositoryBase, is_unique_violation, validate_initial_version,
    validate_next_version, validate_owner, sql_datetime,
)
from storage.sql_server._serialization import clarification_from_payload, to_payload


class SqlServerClarificationRepository(SqlServerRepositoryBase, ClarificationRepository):
    async def create_clarification(
        self, clarification: ClarificationRecord, access_context: AccessContext
    ) -> None:
        validate_owner(clarification, access_context)
        validate_initial_version(clarification)
        if clarification.status is not ClarificationStatus.PENDING:
            raise RepositoryValidationError("New clarification must be pending.")
        try:
            await self._execute(
                """
                INSERT INTO dbo.Clarifications
                    (ClarificationId, ConversationId, CompanyId, UserId,
                     Status, Version, CreatedAt, ExpiresAt, PayloadJson)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    clarification.clarification_id, clarification.conversation_id,
                    clarification.company_id, clarification.user_id,
                    clarification.status.value, clarification.version,
                    sql_datetime(clarification.created_at), sql_datetime(clarification.expires_at),
                    to_payload(clarification),
                ),
            )
        except Exception as exc:
            if is_unique_violation(exc):
                raise RepositoryConflictError(
                    "Clarification exists or a pending clarification already exists for this conversation."
                ) from exc
            raise

    async def get_clarification(
        self, clarification_id: str, access_context: AccessContext
    ) -> Optional[ClarificationRecord]:
        row = await self._fetchone(
            """
            SELECT PayloadJson FROM dbo.Clarifications
            WHERE ClarificationId = ? AND CompanyId = ? AND UserId = ?
            """,
            (clarification_id, access_context.company_id, access_context.user_id),
        )
        return clarification_from_payload(row[0]) if row else None

    async def get_pending_clarification(
        self, conversation_id: str, access_context: AccessContext
    ) -> Optional[ClarificationRecord]:
        row = await self._fetchone(
            """
            SELECT PayloadJson FROM dbo.Clarifications
            WHERE ConversationId = ? AND CompanyId = ? AND UserId = ? AND Status = ?
            """,
            (
                conversation_id, access_context.company_id,
                access_context.user_id, ClarificationStatus.PENDING.value,
            ),
        )
        return clarification_from_payload(row[0]) if row else None

    async def resolve_clarification(
        self, clarification_id: str, resolution: ClarificationResolution,
        access_context: AccessContext, expected_version: int,
    ) -> ClarificationRecord:
        current = await self.get_clarification(clarification_id, access_context)
        if current is None:
            raise RepositoryNotFoundError("Clarification was not found.")
        validate_next_version(replace(current, version=expected_version + 1), expected_version)
        if current.version != expected_version or current.status is not ClarificationStatus.PENDING:
            raise RepositoryConflictError("Clarification is stale or no longer pending.")

        updated = replace(
            current, status=ClarificationStatus.RESOLVED,
            version=expected_version + 1, resolution=resolution,
        )
        row = await self._execute_fetchone(
            """
            UPDATE dbo.Clarifications
            SET Status = ?, Version = ?, PayloadJson = ?
            OUTPUT INSERTED.ClarificationId
            WHERE ClarificationId = ? AND CompanyId = ? AND UserId = ?
              AND Status = ? AND Version = ?
            """,
            (
                updated.status.value, updated.version, to_payload(updated),
                clarification_id, access_context.company_id, access_context.user_id,
                ClarificationStatus.PENDING.value, expected_version,
            ),
        )
        if row is None:
            raise RepositoryConflictError("Clarification was resolved concurrently.")
        return updated
