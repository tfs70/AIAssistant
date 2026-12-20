"""Application composition root and shared infrastructure lifecycle."""

import os
from dataclasses import dataclass, field
from typing import Any

from dotenv import load_dotenv

from storage.elasticsearch.connection import create_elasticsearch_client
from storage.elasticsearch.history_repository import ElasticsearchConversationHistoryRepository
from storage.sql_server.approval_repository import SqlServerApprovalRepository
from storage.sql_server.clarification_repository import SqlServerClarificationRepository
from storage.sql_server.connection import create_sql_server_pool
from storage.sql_server.conversation_state_repository import SqlServerConversationStateRepository
from storage.sql_server.idempotency_ledger_repository import SqlServerIdempotencyLedgerRepository
from storage.sql_server.task_state_repository import SqlServerTaskStateRepository


@dataclass
class ApplicationResources:
    """Shared clients, pools, and repositories for one application process."""

    sql_pool: Any
    elasticsearch_client: Any
    approval_repository: SqlServerApprovalRepository
    clarification_repository: SqlServerClarificationRepository
    conversation_state_repository: SqlServerConversationStateRepository
    idempotency_ledger_repository: SqlServerIdempotencyLedgerRepository
    task_state_repository: SqlServerTaskStateRepository
    history_repository: ElasticsearchConversationHistoryRepository
    _closed: bool = field(default=False, init=False, repr=False)

    async def close(self) -> None:
        """Close shared infrastructure exactly once."""
        if self._closed:
            return

        errors = []
        try:
            await self.elasticsearch_client.close()
        except Exception as exc:
            errors.append(exc)

        try:
            self.sql_pool.close()
            await self.sql_pool.wait_closed()
        except Exception as exc:
            errors.append(exc)

        self._closed = True
        if errors:
            raise errors[0]

    async def __aenter__(self):
        return self

    async def __aexit__(self, exc_type, exc, traceback):
        await self.close()
        return False


async def create_application_resources() -> ApplicationResources:
    """Build the process-wide resource graph from local or deployment settings."""
    load_dotenv()

    sql_dsn = os.getenv("PERSIS_AI_SQLSERVER_DSN")
    elasticsearch_url = os.getenv("PERSIS_AI_ELASTICSEARCH_URL")
    if not sql_dsn:
        raise ValueError("PERSIS_AI_SQLSERVER_DSN is required.")
    if not elasticsearch_url:
        raise ValueError("PERSIS_AI_ELASTICSEARCH_URL is required.")

    sql_pool = await create_sql_server_pool(sql_dsn)
    try:
        elasticsearch_client = create_elasticsearch_client(url=elasticsearch_url)
    except Exception:
        sql_pool.close()
        await sql_pool.wait_closed()
        raise

    return ApplicationResources(
        sql_pool=sql_pool,
        elasticsearch_client=elasticsearch_client,
        approval_repository=SqlServerApprovalRepository(sql_pool),
        clarification_repository=SqlServerClarificationRepository(sql_pool),
        conversation_state_repository=SqlServerConversationStateRepository(sql_pool),
        idempotency_ledger_repository=SqlServerIdempotencyLedgerRepository(sql_pool),
        task_state_repository=SqlServerTaskStateRepository(sql_pool),
        history_repository=ElasticsearchConversationHistoryRepository(elasticsearch_client),
    )
