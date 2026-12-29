"""Provider-neutral result contracts for management report presentation."""

from dataclasses import dataclass
from enum import Enum
from math import isfinite
from typing import Any, Mapping

from application.reporting.contracts import ReportChartType


class ReportValueKind(str, Enum):
    STRING = "string"
    INTEGER = "integer"
    NUMBER = "number"
    BOOLEAN = "boolean"
    DATE = "date"


@dataclass(frozen=True)
class KpiValue:
    metric_id: str
    label: str
    value: int | float
    unit: str | None = None
    comparison_value: int | float | None = None
    comparison_label: str | None = None
    change_percent: float | None = None

    def __post_init__(self) -> None:
        if not self.metric_id.strip() or not self.label.strip():
            raise ValueError("KPI metric_id and label are required.")
        _validate_number(self.value, "KPI value")
        if self.comparison_value is not None:
            _validate_number(self.comparison_value, "KPI comparison_value")
        if self.change_percent is not None:
            _validate_number(self.change_percent, "KPI change_percent")
        if self.comparison_label and self.comparison_value is None:
            raise ValueError("comparison_label requires comparison_value.")


@dataclass(frozen=True)
class TableColumn:
    field_id: str
    label: str
    value_kind: ReportValueKind

    def __post_init__(self) -> None:
        if not self.field_id.strip() or not self.label.strip():
            raise ValueError("Table column field_id and label are required.")


@dataclass(frozen=True)
class TableResult:
    columns: tuple[TableColumn, ...]
    rows: tuple[Mapping[str, Any], ...]
    total_count: int
    truncated: bool = False

    def __post_init__(self) -> None:
        if self.total_count < 0:
            raise ValueError("total_count cannot be negative.")
        field_ids = [column.field_id for column in self.columns]
        if len(field_ids) != len(set(field_ids)):
            raise ValueError("Table column field identifiers must be unique.")
        expected = set(field_ids)
        normalized_rows = []
        for row in self.rows:
            if set(row) != expected:
                raise ValueError("Every table row must contain exactly the declared columns.")
            normalized_rows.append(dict(row))
        if self.total_count < len(normalized_rows):
            raise ValueError("total_count cannot be lower than the returned row count.")
        if self.truncated and self.total_count <= len(normalized_rows):
            raise ValueError("A truncated result must indicate additional rows.")
        object.__setattr__(self, "columns", tuple(self.columns))
        object.__setattr__(self, "rows", tuple(normalized_rows))


@dataclass(frozen=True)
class ChartSeries:
    series_id: str
    label: str

    def __post_init__(self) -> None:
        if not self.series_id.strip() or not self.label.strip():
            raise ValueError("Chart series identifiers and labels are required.")


@dataclass(frozen=True)
class ChartPoint:
    category: str
    values: Mapping[str, int | float]

    def __post_init__(self) -> None:
        if not self.category:
            raise ValueError("Chart point category is required.")
        normalized = dict(self.values)
        for value in normalized.values():
            _validate_number(value, "Chart point value")
        object.__setattr__(self, "values", normalized)


@dataclass(frozen=True)
class ChartResult:
    chart_type: ReportChartType
    category_label: str
    series: tuple[ChartSeries, ...]
    points: tuple[ChartPoint, ...]

    def __post_init__(self) -> None:
        if self.chart_type not in {
            ReportChartType.LINE,
            ReportChartType.BAR,
            ReportChartType.PIE,
        }:
            raise ValueError("ChartResult requires line, bar, or pie chart type.")
        if not self.category_label.strip():
            raise ValueError("Chart category label is required.")
        series_ids = [item.series_id for item in self.series]
        if not series_ids or len(series_ids) != len(set(series_ids)):
            raise ValueError("Chart series must be non-empty and have unique identifiers.")
        allowed = set(series_ids)
        for point in self.points:
            if set(point.values) != allowed:
                raise ValueError("Every chart point must provide exactly one value per series.")
        if not self.points:
            raise ValueError("Chart result must contain at least one point.")
        if self.chart_type == ReportChartType.PIE and len(self.series) != 1:
            raise ValueError("Pie charts must contain exactly one series.")


@dataclass(frozen=True)
class ManagementReportResult:
    report_id: str
    title: str
    kpis: tuple[KpiValue, ...] = ()
    table: TableResult | None = None
    chart: ChartResult | None = None
    generated_at: str | None = None
    data_as_of: str | None = None

    def __post_init__(self) -> None:
        if not self.report_id.strip() or not self.title.strip():
            raise ValueError("Report identifier and title are required.")
        metric_ids = [item.metric_id for item in self.kpis]
        if len(metric_ids) != len(set(metric_ids)):
            raise ValueError("KPI metric identifiers must be unique.")
        if not self.kpis and self.table is None and self.chart is None:
            raise ValueError("A report result must contain at least one presentation section.")


def _validate_number(value: object, field_name: str) -> None:
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise ValueError(f"{field_name} must be numeric.")
    if isinstance(value, float) and not isfinite(value):
        raise ValueError(f"{field_name} must be finite.")
