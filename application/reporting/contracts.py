"""Typed, provider-neutral contracts for approved management reports.

These contracts intentionally contain semantic identifiers only. They never
carry SQL text, database object names, or caller-controlled company scope.
"""

from dataclasses import dataclass, field
from enum import Enum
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
