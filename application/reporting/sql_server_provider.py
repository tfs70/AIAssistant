"""SQL Server adapter for approved, report-specific execution handlers.

The provider never accepts SQL text or database object names from a request.
A handler is registered by trusted application configuration using the
provider_query_id from the semantic registry.
"""

from typing import Protocol

from application.reporting.contracts import ReportQueryPlan
from application.reporting.results import ManagementReportResult
from data_contracts.models import AccessContext


class SqlServerReportHandler(Protocol):
    async def execute(
        self,
        connection,
        plan: ReportQueryPlan,
        access_context: AccessContext,
    ) -> ManagementReportResult:
        """Execute one fixed report implementation on the acquired connection."""
        ...


class SqlServerReportingProvider:
    """Dispatch approved query identifiers to trusted SQL Server handlers."""

    def __init__(self, pool, handlers):
        self._pool = pool
        self._handlers = dict(handlers)
        if not self._handlers:
            raise ValueError("At least one SQL Server report handler is required.")
        if any(not key.strip() for key in self._handlers):
            raise ValueError("Provider query identifiers cannot be empty.")

    async def execute(
        self,
        provider_query_id: str,
        plan: ReportQueryPlan,
        access_context: AccessContext,
    ) -> ManagementReportResult:
        handler = self._handlers.get(provider_query_id)
        if handler is None:
            raise LookupError("The requested report implementation is not configured.")

        if not access_context.company_id or not access_context.user_id:
            raise ValueError("A verified company and user scope are required.")

        async with self._pool.acquire() as connection:
            result = await handler.execute(connection, plan, access_context)

        if not isinstance(result, ManagementReportResult):
            raise TypeError("SQL Server report handler returned an invalid result.")
        return result
