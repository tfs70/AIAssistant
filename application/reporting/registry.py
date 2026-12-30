"""Semantic registry and strict validation for management report plans."""

from datetime import date
from types import MappingProxyType
from typing import Mapping, Protocol

from application.reporting.contracts import (
    FilterClause,
    FilterOperator,
    FilterValueType,
    ReportDefinition,
    ReportQueryPlan,
    ReportValidationError,
    ReportValidationIssue,
)


class SemanticRegistry(Protocol):
    def get_report(self, report_id: str) -> ReportDefinition | None:
        """Return an approved report definition, if it exists."""
        ...


class StaticSemanticRegistry:
    """Immutable registry snapshot suitable for one application configuration."""

    def __init__(self, reports: Mapping[str, ReportDefinition]):
        copied = dict(reports)
        for key, definition in copied.items():
            if key != definition.report_id:
                raise ValueError("Registry key must match ReportDefinition.report_id.")
            if not key.strip():
                raise ValueError("Report identifiers cannot be empty.")
            if definition.default_limit < 1:
                raise ValueError("Report default_limit must be positive.")
            if definition.max_limit < definition.default_limit:
                raise ValueError("Report max_limit cannot be lower than default_limit.")
            if not definition.provider_query_id.strip():
                raise ValueError("provider_query_id is required.")
        self._reports = MappingProxyType(copied)

    def get_report(self, report_id: str) -> ReportDefinition | None:
        return self._reports.get(report_id)


class ReportQueryPlanValidator:
    """Validates model output against an explicitly approved semantic definition."""

    def __init__(self, registry: SemanticRegistry):
        self._registry = registry

    def get_definition(self, report_id: str) -> ReportDefinition | None:
        """Return the registered definition for an approved report identifier."""
        return self._registry.get_report(report_id)

    def validate(self, plan: ReportQueryPlan) -> ReportQueryPlan:
        definition = self.get_definition(plan.report_id)
        if definition is None:
            self._fail("unknown_report", "The requested report is not registered.", "report_id")

        if not plan.metric_ids:
            self._fail("metrics_required", "At least one metric must be selected.", "metric_ids")
        if len(set(plan.metric_ids)) != len(plan.metric_ids):
            self._fail("duplicate_metric", "Metric identifiers must be unique.", "metric_ids")

        unknown_metrics = set(plan.metric_ids) - definition.metrics
        if unknown_metrics:
            self._fail("unsupported_metric", "One or more metrics are not supported by this report.", "metric_ids")

        if len(set(plan.dimension_ids)) != len(plan.dimension_ids):
            self._fail("duplicate_dimension", "Dimension identifiers must be unique.", "dimension_ids")
        if set(plan.dimension_ids) - definition.dimensions:
            self._fail("unsupported_dimension", "One or more dimensions are not supported by this report.", "dimension_ids")

        if plan.chart_type not in definition.chart_types:
            self._fail("unsupported_chart", "The selected chart type is not supported by this report.", "chart_type")

        limit = definition.default_limit if plan.limit is None else plan.limit
        if isinstance(limit, bool) or not isinstance(limit, int) or not 1 <= limit <= definition.max_limit:
            self._fail("invalid_limit", "The requested row limit is outside the report's allowed range.", "limit")
        if isinstance(plan.offset, bool) or not isinstance(plan.offset, int) or not 0 <= plan.offset <= 10_000_000:
            self._fail("invalid_offset", "The requested row offset is outside the allowed range.", "offset")

        seen_filters: set[str] = set()
        for clause in plan.filters:
            if clause.filter_id in seen_filters:
                self._fail("duplicate_filter", "A filter can only be specified once.", "filters")
            seen_filters.add(clause.filter_id)
            filter_definition = definition.filters.get(clause.filter_id)
            if filter_definition is None:
                self._fail("unsupported_filter", "One or more filters are not supported by this report.", "filters")
            if clause.operator not in filter_definition.allowed_operators:
                self._fail("unsupported_filter_operator", "The filter operator is not allowed.", "filters")
            self._validate_filter_value(clause, filter_definition.value_type, filter_definition.max_values)

        for clause in plan.sort:
            if clause.field_id not in set(plan.metric_ids) | set(plan.dimension_ids):
                self._fail("unsupported_sort_field", "Sorting is only allowed on selected metrics or dimensions.", "sort")

        missing_required = {
            filter_id
            for filter_id, filter_definition in definition.filters.items()
            if filter_definition.required and filter_id not in seen_filters
        }
        if missing_required:
            self._fail("required_filter_missing", "A required report filter is missing.", "filters")

        return plan

    def _validate_filter_value(self, clause: FilterClause, value_type: FilterValueType, max_values: int) -> None:
        value = clause.value
        if clause.operator in {FilterOperator.IN, FilterOperator.NOT_IN}:
            if not isinstance(value, (list, tuple)) or not value or len(value) > max_values:
                self._fail("invalid_filter_value", "IN filters require a non-empty bounded list.", "filters")
            for item in value:
                self._validate_scalar(item, value_type)
            return

        if clause.operator == FilterOperator.BETWEEN:
            if not isinstance(value, (list, tuple)) or len(value) != 2:
                self._fail("invalid_filter_value", "BETWEEN filters require exactly two values.", "filters")
            for item in value:
                self._validate_scalar(item, value_type)
            return

        self._validate_scalar(value, value_type)
        if clause.operator == FilterOperator.CONTAINS and value_type != FilterValueType.STRING:
            self._fail("invalid_filter_value", "CONTAINS is only valid for string filters.", "filters")

    def _validate_scalar(self, value: object, value_type: FilterValueType) -> None:
        valid = False
        if value_type == FilterValueType.STRING:
            valid = isinstance(value, str) and bool(value.strip())
        elif value_type == FilterValueType.INTEGER:
            valid = isinstance(value, int) and not isinstance(value, bool)
        elif value_type == FilterValueType.NUMBER:
            valid = isinstance(value, (int, float)) and not isinstance(value, bool)
        elif value_type == FilterValueType.BOOLEAN:
            valid = isinstance(value, bool)
        elif value_type == FilterValueType.DATE:
            if isinstance(value, str):
                try:
                    date.fromisoformat(value)
                    valid = True
                except ValueError:
                    valid = False
        if not valid:
            self._fail("invalid_filter_value", "A filter value does not match its registered type.", "filters")

    @staticmethod
    def _fail(code: str, message: str, field: str | None = None) -> None:
        raise ReportValidationError(ReportValidationIssue(code, message, field))
