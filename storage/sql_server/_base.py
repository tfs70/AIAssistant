"""Small shared SQL execution helpers; repository behavior stays separate."""

from datetime import datetime, timezone
from typing import Any, Optional, Sequence

from data_contracts.errors import RepositoryError


class SqlServerRepositoryBase:
    def __init__(self, pool: Any):
        self._pool = pool

    async def _fetchone(
        self,
        query: str,
        parameters: Sequence[Any] = (),
    ) -> Optional[Any]:
        try:
            async with self._pool.acquire() as connection:
                async with connection.cursor() as cursor:
                    await cursor.execute(query, parameters)
                    row = await cursor.fetchone()
                await connection.commit()
                return row
        except Exception as exc:
            raise RepositoryError("SQL Server read operation failed.") from exc

    async def _execute(
        self,
        query: str,
        parameters: Sequence[Any] = (),
    ) -> int:
        try:
            async with self._pool.acquire() as connection:
                try:
                    async with connection.cursor() as cursor:
                        await cursor.execute(query, parameters)
                        affected = cursor.rowcount
                    await connection.commit()
                    return affected
                except Exception:
                    await connection.rollback()
                    raise
        except RepositoryError:
            raise
        except Exception as exc:
            raise RepositoryError("SQL Server write operation failed.") from exc

    async def _execute_fetchone(
        self,
        query: str,
        parameters: Sequence[Any] = (),
    ) -> Optional[Any]:
        try:
            async with self._pool.acquire() as connection:
                try:
                    async with connection.cursor() as cursor:
                        await cursor.execute(query, parameters)
                        row = await cursor.fetchone()
                    await connection.commit()
                    return row
                except Exception:
                    await connection.rollback()
                    raise
        except RepositoryError:
            raise
        except Exception as exc:
            raise RepositoryError("SQL Server write operation failed.") from exc


def sql_datetime(value: Optional[datetime]) -> Optional[datetime]:
    """Convert aware timestamps to naive UTC for SQL Server datetime2 columns."""
    if value is None:
        return None
    if value.tzinfo is None:
        return value
    return value.astimezone(timezone.utc).replace(tzinfo=None)


def validate_owner(record: Any, access_context: Any) -> None:
    from data_contracts.errors import RepositoryValidationError

    if (
        record.company_id != access_context.company_id
        or record.user_id != access_context.user_id
    ):
        raise RepositoryValidationError(
            "Record ownership does not match the trusted access context."
        )


def validate_initial_version(record: Any) -> None:
    from data_contracts.errors import RepositoryValidationError

    if record.version != 1:
        raise RepositoryValidationError("New state records must start at version 1.")


def validate_next_version(record: Any, expected_version: int) -> None:
    from data_contracts.errors import RepositoryValidationError

    if record.version != expected_version + 1:
        raise RepositoryValidationError(
            "Updated state version must equal expected_version + 1."
        )


def is_unique_violation(error: BaseException) -> bool:
    current = error
    while current is not None:
        message = str(current)
        if "2627" in message or "2601" in message:
            return True
        current = current.__cause__
    return False
