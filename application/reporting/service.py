"""Application service for validated management report execution."""

from dataclasses import replace
from typing import Protocol

from application.reporting.contracts import ReportQueryPlan
from application.reporting.provider import ReportingProvider
from application.reporting.registry import ReportQueryPlanValidator
from application.reporting.results import ManagementReportResult
from data_contracts.models import AccessContext


class ReportingService(Protocol):
    async def execute(
        self,
        plan: ReportQueryPlan,
        access_context: AccessContext,
    ) -> ManagementReportResult:
        ...


class ManagementReportingService:
    """Validates semantic plans before delegating to a trusted data provider."""

    def __init__(
        self,
        validator: ReportQueryPlanValidator,
        provider: ReportingProvider,
    ):
        self._validator = validator
        self._provider = provider

    async def execute(
        self,
        plan: ReportQueryPlan,
        access_context: AccessContext,
    ) -> ManagementReportResult:
        validated_plan = self._validator.validate(plan)
        definition = self._validator.get_definition(validated_plan.report_id)
        if definition is None:
            raise RuntimeError("Validated report definition disappeared from registry.")
        if validated_plan.limit is None:
            validated_plan = replace(validated_plan, limit=definition.default_limit)

        result = await self._provider.execute(
            definition.provider_query_id,
            validated_plan,
            access_context,
        )
        self._validate_result(result, validated_plan)
        return result

    @staticmethod
    def _validate_result(
        result: ManagementReportResult,
        plan: ReportQueryPlan,
    ) -> None:
        if result.report_id != plan.report_id:
            raise ValueError("Reporting provider returned a mismatched report identifier.")

        metric_ids = set(plan.metric_ids)
        field_ids = metric_ids | set(plan.dimension_ids)
        if {item.metric_id for item in result.kpis} - metric_ids:
            raise ValueError("Reporting provider returned an unrequested KPI.")

        if result.table and {column.field_id for column in result.table.columns} - field_ids:
            raise ValueError("Reporting provider returned an unrequested table column.")

        if result.chart:
            if result.chart.chart_type != plan.chart_type:
                raise ValueError("Reporting provider returned an unexpected chart type.")
            if {series.series_id for series in result.chart.series} - metric_ids:
                raise ValueError("Reporting provider returned an unrequested chart series.")
