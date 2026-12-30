"""Typed, provider-neutral contracts for approved management reports.

These contracts intentionally contain semantic identifiers only. They never
carry SQL text, database object names, or caller-controlled company scope.
"""

from dataclasses import dataclass, field
from enum import Enum
from types import MappingProxyType
from typing import Any, Mapping


class FilterValueType(str, Enum):
    STRING = "string"
    INTEGER = "integer"
    NUMBER = "number"
    BOOLEAN = "boolean"
    DATE = "date"


class FilterOperator(str, Enum):
    EQ = "eq"
    NE = "ne"
    IN = "in"
    NOT_IN = "not_in"
    GT = "gt"
    GTE = "gte"
    LT = "lt"
    LTE = "lte"
    BETWEEN = "between"
    CONTAINS = "contains"


class SortDirection(str, Enum):
    ASC = "asc"
    DESC = "desc"


class ReportChartType(str, Enum):
    KPI = "kpi"
    TABLE = "table"
    LINE = "line"
    BAR = "bar"
    PIE = "pie"


@dataclass(frozen=True)
class FilterDefinition:
    """A filter exposed by a report, independent of its physical data source."""

    filter_id: str
    label: str
    value_type: FilterValueType
    allowed_operators: frozenset[FilterOperator]
    required: bool = False
    max_values: int = 100

    def __post_init__(self) -> None:
        if not self.filter_id.strip() or not self.label.strip():
            raise ValueError("Filter identifiers and labels are required.")
        if not self.allowed_operators:
            raise ValueError("At least one filter operator must be allowed.")
        if self.max_values < 1:
            raise ValueError("Filter max_values must be positive.")
        object.__setattr__(self, "allowed_operators", frozenset(self.allowed_operators))


@dataclass(frozen=True)
class ReportDefinition:
    """An approved report and the semantic fields it exposes."""

    report_id: str
    label: str
    description: str
    provider_query_id: str
    metrics: frozenset[str]
    dimensions: frozenset[str]
    filters: Mapping[str, FilterDefinition] = field(default_factory=dict)
    chart_types: frozenset[ReportChartType] = frozenset(
        {ReportChartType.KPI, ReportChartType.TABLE}
    )
    default_limit: int = 100
    max_limit: int = 500

    def __post_init__(self) -> None:
        if not self.report_id.strip() or not self.label.strip():
            raise ValueError("Report identifiers and labels are required.")
        if not self.provider_query_id.strip():
            raise ValueError("provider_query_id is required.")
        if not self.metrics:
            raise ValueError("A report must expose at least one metric.")
        if self.default_limit < 1 or self.max_limit < self.default_limit:
            raise ValueError("Report limits are invalid.")
        if not self.chart_types:
            raise ValueError("A report must support at least one chart type.")
        filters = dict(self.filters)
        if any(key != definition.filter_id for key, definition in filters.items()):
            raise ValueError("Filter mapping keys must match FilterDefinition.filter_id.")
        object.__setattr__(self, "metrics", frozenset(self.metrics))
        object.__setattr__(self, "dimensions", frozenset(self.dimensions))
        object.__setattr__(self, "filters", MappingProxyType(filters))
        object.__setattr__(self, "chart_types", frozenset(self.chart_types))


@dataclass(frozen=True)
class FilterClause:
    filter_id: str
    operator: FilterOperator
    value: Any


@dataclass(frozen=True)
class SortClause:
    field_id: str
    direction: SortDirection = SortDirection.DESC


@dataclass(frozen=True)
class ReportQueryPlan:
    """Model-selected semantic plan; trusted company/user scope is not included."""

    report_id: str
    metric_ids: tuple[str, ...]
    dimension_ids: tuple[str, ...] = ()
    filters: tuple[FilterClause, ...] = ()
    sort: tuple[SortClause, ...] = ()
    limit: int | None = None
    offset: int = 0
    chart_type: ReportChartType = ReportChartType.TABLE


@dataclass(frozen=True)
class ReportValidationIssue:
    code: str
    message: str
    field: str | None = None


class ReportValidationError(ValueError):
    """Raised when a requested plan exceeds the approved semantic contract."""

    def __init__(self, issue: ReportValidationIssue):
        self.issue = issue
        super().__init__(issue.message)
