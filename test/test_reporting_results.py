import pytest

from application.reporting import (
    ChartPoint,
    ChartResult,
    ChartSeries,
    KpiValue,
    ManagementReportResult,
    ReportChartType,
    ReportValueKind,
    TableColumn,
    TableResult,
)


def test_builds_report_with_kpis_table_and_line_chart():
    result = ManagementReportResult(
        report_id="sales.summary",
        title="Sales summary",
        kpis=(
            KpiValue(
                metric_id="net_sales",
                label="Net sales",
                value=1250000,
                unit="IRR",
                comparison_value=1000000,
                comparison_label="Previous period",
                change_percent=25.0,
            ),
        ),
        table=TableResult(
            columns=(
                TableColumn("month", "Month", ReportValueKind.STRING),
                TableColumn("net_sales", "Net sales", ReportValueKind.NUMBER),
            ),
            rows=({"month": "2026-01", "net_sales": 1250000},),
            total_count=1,
        ),
        chart=ChartResult(
            chart_type=ReportChartType.LINE,
            category_label="Month",
            series=(ChartSeries("net_sales", "Net sales"),),
            points=(ChartPoint("2026-01", {"net_sales": 1250000}),),
        ),
        generated_at="2026-12-29T12:00:00Z",
        data_as_of="2026-12-28T23:59:59Z",
    )
    assert result.report_id == "sales.summary"
    assert result.kpis[0].change_percent == 25.0
    assert result.table.total_count == 1
    assert result.chart.chart_type == ReportChartType.LINE


@pytest.mark.parametrize("value", [True, float("nan"), float("inf")])
def test_rejects_invalid_kpi_values(value):
    with pytest.raises(ValueError):
        KpiValue(metric_id="sales", label="Sales", value=value)


def test_rejects_table_rows_with_unregistered_columns():
    with pytest.raises(ValueError, match="exactly the declared columns"):
        TableResult(
            columns=(TableColumn("sales", "Sales", ReportValueKind.NUMBER),),
            rows=({"sales": 10, "internal_id": 5},),
            total_count=1,
        )


def test_rejects_inconsistent_truncated_table_count():
    with pytest.raises(ValueError, match="additional rows"):
        TableResult(
            columns=(TableColumn("sales", "Sales", ReportValueKind.NUMBER),),
            rows=({"sales": 10},),
            total_count=1,
            truncated=True,
        )


def test_rejects_chart_values_for_unknown_series():
    with pytest.raises(ValueError, match="exactly one value per series"):
        ChartResult(
            chart_type=ReportChartType.BAR,
            category_label="Month",
            series=(ChartSeries("sales", "Sales"),),
            points=(ChartPoint("January", {"profit": 12}),),
        )


def test_pie_chart_requires_one_series():
    with pytest.raises(ValueError, match="exactly one series"):
        ChartResult(
            chart_type=ReportChartType.PIE,
            category_label="Product group",
            series=(
                ChartSeries("sales", "Sales"),
                ChartSeries("cost", "Cost"),
            ),
            points=(ChartPoint("A", {"sales": 10, "cost": 5}),),
        )


def test_report_requires_at_least_one_section():
    with pytest.raises(ValueError, match="at least one presentation section"):
        ManagementReportResult(report_id="empty", title="Empty")
