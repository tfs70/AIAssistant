import asyncio

import pytest
from fastapi.testclient import TestClient

from api.main import create_app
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
from application.security import AuthenticatedPrincipal
from data_contracts.models import AccessContext


class FakeResources:
    async def close(self):
        pass


class FakeIdentityProvider:
    async def authenticate(self, token):
        if token != "valid-token":
            raise ValueError("invalid token")
        return AuthenticatedPrincipal(AccessContext("company-1", "manager-1"))


class FakeAuthorizationProvider:
    async def can_access_management_reports(self, access_context):
        return access_context == AccessContext("company-1", "manager-1")


class FakeReportingProvider:
    def __init__(self):
        self.calls = []

    async def execute(self, query_id, plan, access_context):
        self.calls.append((query_id, plan, access_context))
        return ManagementReportResult(
            report_id="sales.summary",
            title="Sales summary",
            kpis=(KpiValue("net_sales", "Net sales", 125000),),
        )


def _service(provider):
    definition = ReportDefinition(
        report_id="sales.summary",
        label="Sales summary",
        description="Approved sales summary.",
        provider_query_id="sales_summary_v1",
        metrics=frozenset({"net_sales"}),
        dimensions=frozenset({"month"}),
        filters={
            "from_date": FilterDefinition(
                filter_id="from_date",
                label="From date",
                value_type=FilterValueType.DATE,
                allowed_operators=frozenset({FilterOperator.GTE}),
                required=True,
            )
        },
        chart_types=frozenset({ReportChartType.KPI, ReportChartType.TABLE}),
    )
    validator = ReportQueryPlanValidator(
        StaticSemanticRegistry({definition.report_id: definition})
    )
    return ManagementReportingService(validator, provider)


def _app(reporting_service=None):
    async def create_resources():
        return FakeResources()

    app = create_app(resources_factory=create_resources)
    app.state.identity_provider = FakeIdentityProvider()
    app.state.authorization_provider = FakeAuthorizationProvider()
    app.state.reporting_service = reporting_service
    return app


def _payload():
    return {
        "report_id": "sales.summary",
        "metric_ids": ["net_sales"],
        "filters": [
            {"filter_id": "from_date", "operator": "gte", "value": "2026-01-01"}
        ],
        "chart_type": "kpi",
    }


def test_report_query_requires_verified_bearer_token():
    with TestClient(_app(_service(FakeReportingProvider()))) as client:
        response = client.post("/api/v1/reports/query", json=_payload())

    assert response.status_code == 401


def test_report_query_fails_closed_without_reporting_service():
    with TestClient(_app()) as client:
        response = client.post(
            "/api/v1/reports/query",
            json=_payload(),
            headers={"Authorization": "Bearer valid-token"},
        )

    assert response.status_code == 503


def test_report_query_returns_typed_result_and_uses_verified_scope():
    provider = FakeReportingProvider()
    with TestClient(_app(_service(provider))) as client:
        response = client.post(
            "/api/v1/reports/query",
            json=_payload(),
            headers={"Authorization": "Bearer valid-token"},
        )

    assert response.status_code == 200
    assert response.json()["report_id"] == "sales.summary"
    assert response.json()["kpis"][0]["value"] == 125000
    assert provider.calls[0][0] == "sales_summary_v1"
    assert provider.calls[0][2] == AccessContext("company-1", "manager-1")


def test_report_query_rejects_unregistered_metric_before_provider_call():
    provider = FakeReportingProvider()
    payload = _payload()
    payload["metric_ids"] = ["private_salary"]
    with TestClient(_app(_service(provider))) as client:
        response = client.post(
            "/api/v1/reports/query",
            json=payload,
            headers={"Authorization": "Bearer valid-token"},
        )

    assert response.status_code == 422
    assert response.json()["detail"]["code"] == "unsupported_metric"
    assert provider.calls == []


def test_report_query_rejects_extra_scope_fields():
    payload = _payload()
    payload["company_id"] = "attacker-company"
    with TestClient(_app(_service(FakeReportingProvider()))) as client:
        response = client.post(
            "/api/v1/reports/query",
            json=payload,
            headers={"Authorization": "Bearer valid-token"},
        )

    assert response.status_code == 422


class DirectFakeProvider:
    def __init__(self, result):
        self.result = result
        self.calls = []

    async def execute(self, query_id, plan, access_context):
        self.calls.append((query_id, plan, access_context))
        return self.result


def test_service_passes_only_validated_plan_and_trusted_access_context():
    async def run_test():
    definition = ReportDefinition(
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
    result = ManagementReportResult(
        report_id="sales.summary",
        title="Sales summary",
        kpis=(KpiValue("net_sales", "Net sales", 125000),),
    )
    provider = DirectFakeProvider(result)
    service = ManagementReportingService(
        ReportQueryPlanValidator(StaticSemanticRegistry({"sales.summary": definition})),
        provider,
    )
    scope = AccessContext("company-1", "manager-1")
    plan = ReportQueryPlan(
        report_id="sales.summary",
        metric_ids=("net_sales",),
        filters=(FilterClause("from_date", FilterOperator.GTE, "2026-01-01"),),
        chart_type=ReportChartType.KPI,
    )

        assert await service.execute(plan, scope) == result
        assert provider.calls == [("sales_summary_v1", plan, scope)]
    asyncio.run(run_test())


def test_service_does_not_call_provider_for_invalid_plan():
    async def run_test():
    definition = ReportDefinition(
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
    provider = DirectFakeProvider(
        ManagementReportResult("sales.summary", "Sales summary", kpis=(KpiValue("net_sales", "Net sales", 1),))
    )
    service = ManagementReportingService(
        ReportQueryPlanValidator(StaticSemanticRegistry({"sales.summary": definition})),
        provider,
    )
    plan = ReportQueryPlan(
        report_id="sales.summary",
        metric_ids=("unapproved_metric",),
        filters=(FilterClause("from_date", FilterOperator.GTE, "2026-01-01"),),
        chart_type=ReportChartType.KPI,
    )

        with pytest.raises(ReportValidationError):
            await service.execute(plan, AccessContext("company-1", "manager-1"))
        assert provider.calls == []
    asyncio.run(run_test())


def test_service_rejects_provider_result_with_unrequested_kpi():
    async def run_test():
    definition = ReportDefinition(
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
    provider = DirectFakeProvider(
        ManagementReportResult("sales.summary", "Sales summary", kpis=(KpiValue("invoice_count", "Invoice count", 4),))
    )
    service = ManagementReportingService(
        ReportQueryPlanValidator(StaticSemanticRegistry({"sales.summary": definition})),
        provider,
    )
    plan = ReportQueryPlan(
        report_id="sales.summary",
        metric_ids=("net_sales",),
        filters=(FilterClause("from_date", FilterOperator.GTE, "2026-01-01"),),
        chart_type=ReportChartType.KPI,
    )

        with pytest.raises(ValueError, match="unrequested KPI"):
            await service.execute(plan, AccessContext("company-1", "manager-1"))
    asyncio.run(run_test())
