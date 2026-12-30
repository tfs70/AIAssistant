import pytest

from application.reporting import (
    FilterClause,
    FilterDefinition,
    FilterOperator,
    FilterValueType,
    ReportChartType,
    ReportDefinition,
    ReportQueryPlan,
    ReportQueryPlanValidator,
    ReportValidationError,
    SortClause,
    SortDirection,
    StaticSemanticRegistry,
)


@pytest.fixture
def validator():
    report = ReportDefinition(
        report_id="sales.summary",
        label="Sales summary",
        description="Approved sales summary report.",
        provider_query_id="sales_summary_v1",
        metrics=frozenset({"net_sales", "invoice_count"}),
        dimensions=frozenset({"month", "salesperson"}),
        filters={
            "from_date": FilterDefinition(
                filter_id="from_date",
                label="From date",
                value_type=FilterValueType.DATE,
                allowed_operators=frozenset({FilterOperator.GTE}),
                required=True,
            ),
            "status": FilterDefinition(
                filter_id="status",
                label="Invoice status",
                value_type=FilterValueType.STRING,
                allowed_operators=frozenset({FilterOperator.EQ, FilterOperator.IN}),
            ),
        },
        chart_types=frozenset({ReportChartType.KPI, ReportChartType.TABLE, ReportChartType.LINE}),
        default_limit=50,
        max_limit=200,
    )
    return ReportQueryPlanValidator(StaticSemanticRegistry({report.report_id: report}))


def valid_plan(**overrides):
    values = {
        "report_id": "sales.summary",
        "metric_ids": ("net_sales",),
        "dimension_ids": ("month",),
        "filters": (FilterClause("from_date", FilterOperator.GTE, "2026-01-01"),),
        "sort": (SortClause("month", SortDirection.ASC),),
        "chart_type": ReportChartType.LINE,
    }
    values.update(overrides)
    return ReportQueryPlan(**values)


def test_accepts_registered_report_plan(validator):
    plan = valid_plan()
    assert validator.validate(plan) == plan


def test_rejects_unknown_report(validator):
    with pytest.raises(ReportValidationError) as error:
        validator.validate(valid_plan(report_id="unknown"))
    assert error.value.issue.code == "unknown_report"


def test_rejects_unsupported_metric(validator):
    with pytest.raises(ReportValidationError) as error:
        validator.validate(valid_plan(metric_ids=("gross_profit",)))
    assert error.value.issue.code == "unsupported_metric"


def test_rejects_unsupported_dimension(validator):
    with pytest.raises(ReportValidationError) as error:
        validator.validate(valid_plan(dimension_ids=("customer_phone",)))
    assert error.value.issue.code == "unsupported_dimension"


def test_rejects_invalid_filter_type(validator):
    with pytest.raises(ReportValidationError) as error:
        validator.validate(
            valid_plan(filters=(FilterClause("from_date", FilterOperator.GTE, "not-a-date"),))
        )
    assert error.value.issue.code == "invalid_filter_value"


def test_rejects_unregistered_filter(validator):
    with pytest.raises(ReportValidationError) as error:
        validator.validate(
            valid_plan(
                filters=(
                    FilterClause("from_date", FilterOperator.GTE, "2026-01-01"),
                    FilterClause("company_id", FilterOperator.EQ, "other-company"),
                )
            )
        )
    assert error.value.issue.code == "unsupported_filter"


def test_rejects_excessive_limit(validator):
    with pytest.raises(ReportValidationError) as error:
        validator.validate(valid_plan(limit=201))
    assert error.value.issue.code == "invalid_limit"


def test_rejects_invalid_offset(validator):
    with pytest.raises(ReportValidationError) as error:
        validator.validate(valid_plan(offset=-1))
    assert error.value.issue.code == "invalid_offset"


def test_rejects_unsupported_chart_type(validator):
    with pytest.raises(ReportValidationError) as error:
        validator.validate(valid_plan(chart_type=ReportChartType.PIE))
    assert error.value.issue.code == "unsupported_chart"


def test_rejects_missing_required_filter(validator):
    with pytest.raises(ReportValidationError) as error:
        validator.validate(valid_plan(filters=()))
    assert error.value.issue.code == "required_filter_missing"


def test_rejects_sorting_by_unselected_field(validator):
    with pytest.raises(ReportValidationError) as error:
        validator.validate(valid_plan(sort=(SortClause("customer_id"),)))
    assert error.value.issue.code == "unsupported_sort_field"
