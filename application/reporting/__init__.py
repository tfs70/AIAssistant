"""Management reporting semantic and presentation contracts."""

from application.reporting.contracts import (
    FilterClause,
    FilterDefinition,
    FilterOperator,
    FilterValueType,
    ReportChartType,
    ReportDefinition,
    ReportQueryPlan,
    ReportValidationError,
    SortClause,
    SortDirection,
)
from application.reporting.provider import ReportingProvider
from application.reporting.service import ManagementReportingService, ReportingService
from application.reporting.registry import (
    ReportQueryPlanValidator,
    SemanticRegistry,
    StaticSemanticRegistry,
)
from application.reporting.results import (
    ChartPoint,
    ChartResult,
    ChartSeries,
    KpiValue,
    ManagementReportResult,
    ReportValueKind,
    TableColumn,
    TableResult,
)

__all__ = [
    "ChartPoint",
    "ChartResult",
    "ChartSeries",
    "FilterClause",
    "FilterDefinition",
    "FilterOperator",
    "FilterValueType",
    "KpiValue",
    "ManagementReportResult",
    "ReportChartType",
    "ReportDefinition",
    "ReportQueryPlan",
    "ReportQueryPlanValidator",
    "ReportValidationError",
    "ReportingProvider",
    "ReportingService",
    "ManagementReportingService",
    "ReportValueKind",
    "SemanticRegistry",
    "SortClause",
    "SortDirection",
    "StaticSemanticRegistry",
    "TableColumn",
    "TableResult",
]
