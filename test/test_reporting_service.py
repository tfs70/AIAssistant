import asyncio

import pytest

from application.reporting import (
    FilterClause,
    FilterDefinition,
    FilterOperator,
    FilterValueType,
    KpiValue,
    ManagementReportResult,
    ReportChartType,
    ReportDefinition,
    ReportQueryPlan,
    ReportQueryPlanValidator,
    ReportValidationError,
    StaticSemanticRegistry,
)
from application.reporting.service import ManagementReportingService
from data_contracts.models import AccessContext


class FakeProvider:
    def __init__(self, result):
        self.result = result
        self.calls = []

    async def execute(self, query_id, plan, access_context):
        self.calls.append((query_id, plan, access_context))
        return self.result


def _definition():
    return ReportDefinition(
        report_id="sales.summary",
        label="Sales summary",
        description="Approved sales summary.",
        provider_query_id="sales_summary_v1",
        metrics=frozenset({"net_sales"}),
        dimensions=frozenset(),
        filters={
            "from_date": FilterDefinition(
                "from_date",
                "From date",
                FilterValueType.DATE,
                frozenset({FilterOperator.GTE}),
                required=True,
            )
        },
        chart_types=frozenset({ReportChartType.KPI}),
    )


def _plan(metric_id="net_sales"):
    return ReportQueryPlan(
        report_id="sales.summary",
        metric_ids=(metric_id,),
        filters=(FilterClause("from_date", FilterOperator.GTE, "2026-01-01"),),
        chart_type=ReportChartType.KPI,
    )


def _service(provider):
    definition = _definition()
    validator = ReportQueryPlanValidator(
        StaticSemanticRegistry({definition.report_id: definition})
    )
    return ManagementReportingService(validator, provider)


def test_service_passes_validated_plan_and_trusted_access_context():
    result = ManagementReportResult(
        report_id="sales.summary",
        title="Sales summary",
        kpis=(KpiValue("net_sales", "Net sales", 125000),),
    )
    provider = FakeProvider(result)
    service = _service(provider)
    scope = AccessContext("company-1", "manager-1")

    actual = asyncio.run(service.execute(_plan(), scope))

    assert actual == result
    assert provider.calls[0][0] == "sales_summary_v1"
    assert provider.calls[0][1].limit == 100
    assert provider.calls[0][2] == scope


def test_service_does_not_call_provider_for_invalid_plan():
    provider = FakeProvider(
        ManagementReportResult(
            "sales.summary",
            "Sales summary",
            kpis=(KpiValue("net_sales", "Net sales", 1),),
        )
    )
    service = _service(provider)

    with pytest.raises(ReportValidationError):
        asyncio.run(
            service.execute(
                _plan("unapproved_metric"),
                AccessContext("company-1", "manager-1"),
            )
        )

    assert provider.calls == []


def test_service_rejects_provider_result_with_unrequested_kpi():
    provider = FakeProvider(
        ManagementReportResult(
            "sales.summary",
            "Sales summary",
            kpis=(KpiValue("invoice_count", "Invoice count", 4),),
        )
    )
    service = _service(provider)

    with pytest.raises(ValueError, match="unrequested KPI"):
        asyncio.run(
            service.execute(
                _plan(),
                AccessContext("company-1", "manager-1"),
            )
        )
