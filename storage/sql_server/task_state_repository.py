"""SQL Server adapter for Task State."""

from typing import Optional

from data_contracts.errors import RepositoryConflictError, RepositoryNotFoundError
from data_contracts.models import AccessContext, TaskStateRecord
from data_contracts.repositories import TaskStateRepository
from storage.sql_server._base import (
    SqlServerRepositoryBase,
    is_unique_violation,
    validate_initial_version,
    validate_next_version,
    validate_owner,
)
from storage.sql_server._serialization import task_state_from_payload, to_payload


class SqlServerTaskStateRepository(SqlServerRepositoryBase, TaskStateRepository):
    async def create_task(
        self,
        task: TaskStateRecord,
        access_context: AccessContext,
    ) -> None:
        validate_owner(task, access_context)
        validate_initial_version(task)
        try:
            await self._execute(
                """
                INSERT INTO dbo.TaskStates
                    (TaskId, ConversationId, CompanyId, UserId, Status,
                     Version, UpdatedAt, PayloadJson)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    task.task_id, task.conversation_id, task.company_id,
                    task.user_id, task.status.value, task.version,
                    task.updated_at, to_payload(task),
                ),
            )
        except Exception as exc:
            if is_unique_violation(exc):
                raise RepositoryConflictError("Task state already exists.") from exc
            raise

    async def get_task(
        self,
        task_id: str,
        access_context: AccessContext,
    ) -> Optional[TaskStateRecord]:
        row = await self._fetchone(
            """
            SELECT PayloadJson
            FROM dbo.TaskStates
            WHERE TaskId = ? AND CompanyId = ? AND UserId = ?
            """,
            (task_id, access_context.company_id, access_context.user_id),
        )
        return task_state_from_payload(row[0]) if row else None

    async def update_task(
        self,
        task: TaskStateRecord,
        access_context: AccessContext,
        expected_version: int,
    ) -> TaskStateRecord:
        validate_owner(task, access_context)
        validate_next_version(task, expected_version)
        row = await self._execute_fetchone(
            """
            UPDATE dbo.TaskStates
            SET Status = ?, Version = ?, UpdatedAt = ?, PayloadJson = ?
            OUTPUT INSERTED.TaskId
            WHERE TaskId = ? AND CompanyId = ? AND UserId = ? AND Version = ?
            """,
            (
                task.status.value, task.version, task.updated_at, to_payload(task),
                task.task_id, access_context.company_id, access_context.user_id,
                expected_version,
            ),
        )
        if row is not None:
            return task

        existing = await self.get_task(task.task_id, access_context)
        if existing is None:
            raise RepositoryNotFoundError("Task state was not found.")
        raise RepositoryConflictError("Task state version is stale.")
