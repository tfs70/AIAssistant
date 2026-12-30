"""Provider contract for executing approved management report queries."""

from typing import Protocol

from application.reporting.contracts import ReportQueryPlan
from application.reporting.results import ManagementReportResult
from data_contracts.models import AccessContext


class ReportingProvider(Protocol):
    """Executes a registered query using trusted, server-derived tenant scope."""

    async def execute(
        self,
        provider_query_id: str,
        plan: ReportQueryPlan,
        access_context: AccessContext,
    ) -> ManagementReportResult:
        """Return a typed result; implementations must enforce access_context."""
        ...
