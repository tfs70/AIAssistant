import asyncio
from contextlib import asynccontextmanager

import pytest

from application.reporting.contracts import ReportChartType, ReportQueryPlan
from application.reporting.results import KpiValue, ManagementReportResult
from application.reporting.sql_server_provider import SqlServerReportingProvider
from data_contracts.models import AccessContext


class FakeConnection:
    pass


class FakePool:
    def __init__(self):
        self.connection = FakeConnection()
        self.acquire_count = 0
        self.release_count = 0

    @asynccontextmanager
    async def acquire(self):
        self.acquire_count += 1
        try:
            yield self.connection
        finally:
            self.release_count += 1


class FakeHandler:
    def __init__(self):
        self.calls = []

    async def execute(self, connection, plan, access_context):
        self.calls.append((connection, plan, access_context))
        return ManagementReportResult(
            report_id="sales.summary",
            title="Sales summary",
            kpis=(KpiValue("net_sales", "Net sales", 100),),
        )


def test_sql_server_provider_dispatches_only_registered_query_and_passes_scope():
    pool = FakePool()
    handler = FakeHandler()
    provider = SqlServerReportingProvider(
        pool,
        {"sales_summary_v1": handler},
    )
    plan = ReportQueryPlan(
        report_id="sales.summary",
        metric_ids=("net_sales",),
        chart_type=ReportChartType.KPI,
        limit=100,
    )
    scope = AccessContext("company-1", "manager-1")

    result = asyncio.run(provider.execute("sales_summary_v1", plan, scope))

    assert result.report_id == "sales.summary"
    assert handler.calls == [(pool.connection, plan, scope)]
    assert pool.acquire_count == 1
    assert pool.release_count == 1


def test_sql_server_provider_rejects_unknown_query_without_acquiring_connection():
    pool = FakePool()
    provider = SqlServerReportingProvider(pool, {"sales_summary_v1": FakeHandler()})

    with pytest.raises(LookupError):
        asyncio.run(
            provider.execute(
                "caller_supplied_sql",
                ReportQueryPlan("sales.summary", ("net_sales",)),
                AccessContext("company-1", "manager-1"),
            )
        )

    assert pool.acquire_count == 0


def test_sql_server_provider_requires_verified_company_and_user_scope():
    pool = FakePool()
    provider = SqlServerReportingProvider(pool, {"sales_summary_v1": FakeHandler()})

    with pytest.raises(ValueError, match="verified company and user scope"):
        asyncio.run(
            provider.execute(
                "sales_summary_v1",
                ReportQueryPlan("sales.summary", ("net_sales",)),
                AccessContext("", "manager-1"),
            )
        )

    assert pool.acquire_count == 0


def test_sql_server_provider_rejects_invalid_handler_result():
    class InvalidHandler:
        async def execute(self, connection, plan, access_context):
            return {"report_id": "sales.summary"}

    pool = FakePool()
    provider = SqlServerReportingProvider(pool, {"sales_summary_v1": InvalidHandler()})

    with pytest.raises(TypeError, match="invalid result"):
        asyncio.run(
            provider.execute(
                "sales_summary_v1",
                ReportQueryPlan("sales.summary", ("net_sales",)),
                AccessContext("company-1", "manager-1"),
            )
        )

    assert pool.release_count == 1
