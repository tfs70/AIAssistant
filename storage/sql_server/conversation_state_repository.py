"""SQL Server adapter for Conversation State."""

from dataclasses import replace
from typing import Optional

from data_contracts.errors import RepositoryConflictError, RepositoryNotFoundError
from data_contracts.models import AccessContext, ConversationStateRecord
from data_contracts.repositories import ConversationStateRepository
from storage.sql_server._base import (
    SqlServerRepositoryBase,
    is_unique_violation,
    validate_initial_version,
    validate_next_version,
    validate_owner,
    sql_datetime,
)
from storage.sql_server._serialization import conversation_state_from_payload, to_payload


class SqlServerConversationStateRepository(
    SqlServerRepositoryBase, ConversationStateRepository
):
    async def get_state(
        self,
        conversation_id: str,
        access_context: AccessContext,
    ) -> Optional[ConversationStateRecord]:
        row = await self._fetchone(
            """
            SELECT PayloadJson
            FROM dbo.ConversationStates
            WHERE ConversationId = ? AND CompanyId = ? AND UserId = ?
            """,
            (conversation_id, access_context.company_id, access_context.user_id),
        )
        return conversation_state_from_payload(row[0]) if row else None

    async def create_state(
        self,
        state: ConversationStateRecord,
        access_context: AccessContext,
    ) -> None:
        validate_owner(state, access_context)
        validate_initial_version(state)
        try:
            await self._execute(
                """
                INSERT INTO dbo.ConversationStates
                    (ConversationId, CompanyId, UserId, DomainId, Status,
                     Version, UpdatedAt, PayloadJson)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    state.conversation_id, state.company_id, state.user_id,
                    state.domain_id, state.status.value, state.version,
                    sql_datetime(state.updated_at), to_payload(state),
                ),
            )
        except Exception as exc:
            if is_unique_violation(exc):
                raise RepositoryConflictError("Conversation state already exists.") from exc
            raise

    async def update_state(
        self,
        state: ConversationStateRecord,
        access_context: AccessContext,
        expected_version: int,
    ) -> ConversationStateRecord:
        validate_owner(state, access_context)
        validate_next_version(state, expected_version)
        row = await self._execute_fetchone(
            """
            UPDATE dbo.ConversationStates
            SET DomainId = ?, Status = ?, Version = ?, UpdatedAt = ?, PayloadJson = ?
            OUTPUT INSERTED.ConversationId
            WHERE ConversationId = ? AND CompanyId = ? AND UserId = ? AND Version = ?
            """,
            (
                state.domain_id, state.status.value, state.version, state.updated_at,
                to_payload(state), state.conversation_id, access_context.company_id,
                access_context.user_id, expected_version,
            ),
        )
        if row is not None:
            return state

        existing = await self.get_state(state.conversation_id, access_context)
        if existing is None:
            raise RepositoryNotFoundError("Conversation state was not found.")
        raise RepositoryConflictError("Conversation state version is stale.")
