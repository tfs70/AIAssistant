"""SQL Server adapter for the Idempotency Ledger."""

from datetime import datetime, timezone
from typing import Optional

from data_contracts.errors import (
    RepositoryConflictError,
    RepositoryNotFoundError,
    RepositoryValidationError,
)
from data_contracts.models import (
    AccessContext,
    IdempotencyRecord,
    IdempotencyStatus,
)
from data_contracts.repositories import IdempotencyLedgerRepository
from storage.sql_server._base import (
    SqlServerRepositoryBase,
    is_unique_violation,
    sql_datetime,
    validate_owner,
)


class SqlServerIdempotencyLedgerRepository(
    SqlServerRepositoryBase, IdempotencyLedgerRepository
):
    @staticmethod
    def _record_from_row(row) -> IdempotencyRecord:
        created_at = row[7]
        updated_at = row[8]
        if created_at.tzinfo is None:
            created_at = created_at.replace(tzinfo=timezone.utc)
        if updated_at.tzinfo is None:
            updated_at = updated_at.replace(tzinfo=timezone.utc)

        return IdempotencyRecord(
            company_id=row[0],
            user_id=row[1],
            conversation_id=row[2],
            message_id=row[3],
            idempotency_key=row[4],
            payload_hash=row[5],
            status=IdempotencyStatus(row[6]),
            created_at=created_at,
            updated_at=updated_at,
        )

    @staticmethod
    def _validate_reservation(record: IdempotencyRecord) -> None:
        required_values = (
            record.company_id,
            record.user_id,
            record.conversation_id,
            record.message_id,
            record.idempotency_key,
            record.payload_hash,
        )
        if any(not isinstance(value, str) or not value.strip() for value in required_values):
            raise RepositoryValidationError(
                "Idempotency reservation identifiers and payload hash are required."
            )
        if record.status is not IdempotencyStatus.PENDING:
            raise RepositoryValidationError("New idempotency reservations must be pending.")

    async def reserve(
        self,
        record: IdempotencyRecord,
        access_context: AccessContext,
    ) -> IdempotencyRecord:
        validate_owner(record, access_context)
        self._validate_reservation(record)

        unique_error = None
        try:
            row = await self._execute_fetchone(
                """
                INSERT INTO dbo.IdempotencyLedger
                    (CompanyId, UserId, ConversationId, MessageId,
                     IdempotencyKey, PayloadHash, Status, CreatedAt, UpdatedAt)
                OUTPUT INSERTED.CompanyId, INSERTED.UserId, INSERTED.ConversationId,
                       INSERTED.MessageId, INSERTED.IdempotencyKey, INSERTED.PayloadHash,
                       INSERTED.Status, INSERTED.CreatedAt, INSERTED.UpdatedAt
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    record.company_id,
                    record.user_id,
                    record.conversation_id,
                    record.message_id,
                    record.idempotency_key,
                    record.payload_hash,
                    record.status.value,
                    sql_datetime(record.created_at),
                    sql_datetime(record.updated_at),
                ),
            )
            return self._record_from_row(row)
        except Exception as exc:
            if not is_unique_violation(exc):
                raise
            unique_error = exc

        existing = await self._fetchone(
            """
            SELECT TOP (1)
                   CompanyId, UserId, ConversationId, MessageId,
                   IdempotencyKey, PayloadHash, Status, CreatedAt, UpdatedAt,
                   (SELECT COUNT(1)
                    FROM dbo.IdempotencyLedger
                    WHERE CompanyId = ? AND UserId = ? AND ConversationId = ?
                      AND (MessageId = ? OR IdempotencyKey = ?)) AS MatchCount
            FROM dbo.IdempotencyLedger
            WHERE CompanyId = ? AND UserId = ? AND ConversationId = ?
              AND (MessageId = ? OR IdempotencyKey = ?)
            """,
            (
                record.company_id, record.user_id, record.conversation_id,
                record.message_id, record.idempotency_key,
                record.company_id, record.user_id, record.conversation_id,
                record.message_id, record.idempotency_key,
            ),
        )
        if row is None:
            raise RepositoryConflictError("Idempotency key or message ID already exists.") from unique_error

        existing_record = self._record_from_row(row)
        if (
            row[9] != 1
            or existing_record.message_id != record.message_id
            or existing_record.idempotency_key != record.idempotency_key
            or existing_record.payload_hash != record.payload_hash
        ):
            raise RepositoryConflictError(
                "Idempotency key or message ID was reused with different request data."
            ) from unique_error
        return existing_record

    async def mark_completed(
        self,
        conversation_id: str,
        message_id: str,
        access_context: AccessContext,
    ) -> IdempotencyRecord:
        row = await self._execute_fetchone(
            """
            UPDATE dbo.IdempotencyLedger
            SET Status = ?,
                UpdatedAt = CASE WHEN Status = ? THEN ? ELSE UpdatedAt END
            OUTPUT INSERTED.CompanyId, INSERTED.UserId, INSERTED.ConversationId,
                   INSERTED.MessageId, INSERTED.IdempotencyKey, INSERTED.PayloadHash,
                   INSERTED.Status, INSERTED.CreatedAt, INSERTED.UpdatedAt
            WHERE ConversationId = ? AND MessageId = ?
              AND CompanyId = ? AND UserId = ?
            """,
            (
                IdempotencyStatus.COMPLETED.value,
                IdempotencyStatus.PENDING.value,
                sql_datetime(datetime.now(timezone.utc)),
                conversation_id,
                message_id,
                access_context.company_id,
                access_context.user_id,
            ),
        )
        if row is not None:
            return self._record_from_row(row)

        existing = await self._fetchone(
            """
            SELECT CompanyId, UserId, ConversationId, MessageId,
                   IdempotencyKey, PayloadHash, Status, CreatedAt, UpdatedAt
            FROM dbo.IdempotencyLedger
            WHERE ConversationId = ? AND MessageId = ?
              AND CompanyId = ? AND UserId = ?
            """,
            (
                conversation_id,
                message_id,
                access_context.company_id,
                access_context.user_id,
            ),
        )
        if existing is None:
            raise RepositoryNotFoundError("Idempotency reservation was not found.")
        return self._record_from_row(existing)
