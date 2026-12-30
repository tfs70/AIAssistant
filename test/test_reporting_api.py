from fastapi.testclient import TestClient

from api.main import create_app
from application.reporting import (
    FilterDefinition,
    FilterOperator,
    FilterValueType,
    KpiValue,
    ManagementReportResult,
    ReportChartType,
    ReportDefinition,
    ReportQueryPlanValidator,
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
    payload = _payload()
    payload["limit"] = 25
    payload["offset"] = 50
    with TestClient(_app(_service(provider))) as client:
        response = client.post(
            "/api/v1/reports/query",
            json=payload,
            headers={"Authorization": "Bearer valid-token"},
        )

    assert response.status_code == 200
    assert response.json()["report_id"] == "sales.summary"
    assert response.json()["kpis"][0]["value"] == 125000
    assert provider.calls[0][0] == "sales_summary_v1"
    assert provider.calls[0][1].limit == 25
    assert provider.calls[0][1].offset == 50
    assert provider.calls[0][2] == AccessContext("company-1", "manager-1")


def test_report_query_rejects_excessive_offset():
    payload = _payload()
    payload["offset"] = 10_000_001
    with TestClient(_app(_service(FakeReportingProvider()))) as client:
        response = client.post(
            "/api/v1/reports/query",
            json=payload,
            headers={"Authorization": "Bearer valid-token"},
        )

    assert response.status_code == 422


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
