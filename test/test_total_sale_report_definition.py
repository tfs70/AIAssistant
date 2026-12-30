import pytest

from application.reporting import (
    FilterClause,
    FilterOperator,
    ReportChartType,
    ReportQueryPlan,
    ReportQueryPlanValidator,
    ReportValidationError,
)
from application.reporting.reports.total_sale import (
    TOTAL_SALE_REPORT,
    create_total_sale_registry,
)


@pytest.fixture
def validator():
    return ReportQueryPlanValidator(create_total_sale_registry())


def _plan(**overrides):
    values = {
        "report_id": "total-sale",
        "metric_ids": ("sum_net_value",),
        "dimension_ids": ("product",),
        "filters": (
            FilterClause("from_date", FilterOperator.GTE, "2026-01-01"),
            FilterClause("to_date", FilterOperator.LTE, "2026-01-31"),
        ),
        "chart_type": ReportChartType.TABLE,
    }
    values.update(overrides)
    return ReportQueryPlan(**values)


def test_total_sale_report_exposes_approved_provider_and_semantics():
    assert TOTAL_SALE_REPORT.provider_query_id == "persis.total_sale.v1"
    assert "sum_net_value" in TOTAL_SALE_REPORT.metrics
    assert "product" in TOTAL_SALE_REPORT.dimensions
    assert TOTAL_SALE_REPORT.default_limit == 50
    assert TOTAL_SALE_REPORT.max_limit == 500


def test_accepts_total_sale_plan_with_required_date_range(validator):
    plan = _plan()
    assert validator.validate(plan) == plan


def test_rejects_total_sale_plan_without_date_range(validator):
    with pytest.raises(ReportValidationError) as error:
        validator.validate(_plan(filters=()))
    assert error.value.issue.code == "required_filter_missing"


def test_rejects_unapproved_total_sale_filter(validator):
    with pytest.raises(ReportValidationError) as error:
        validator.validate(
            _plan(
                filters=(
                    FilterClause("from_date", FilterOperator.GTE, "2026-01-01"),
                    FilterClause("to_date", FilterOperator.LTE, "2026-01-31"),
                    FilterClause("tenant_ids", FilterOperator.IN, [1]),
                )
            )
        )
    assert error.value.issue.code == "unsupported_filter"


def test_rejects_tenant_and_employee_scope_as_model_filters(validator):
    for filter_id in ("tenant_ids", "sale_employee_ids"):
        with pytest.raises(ReportValidationError) as error:
            validator.validate(
                _plan(
                    filters=(
                        FilterClause("from_date", FilterOperator.GTE, "2026-01-01"),
                        FilterClause("to_date", FilterOperator.LTE, "2026-01-31"),
                        FilterClause(filter_id, FilterOperator.IN, [1]),
                    )
                )
            )
        assert error.value.issue.code == "unsupported_filter"


def test_rejects_unconfirmed_warehouse_filter_until_procedure_signature_is_reconciled(validator):
    with pytest.raises(ReportValidationError) as error:
        validator.validate(
            _plan(
                filters=(
                    FilterClause("from_date", FilterOperator.GTE, "2026-01-01"),
                    FilterClause("to_date", FilterOperator.LTE, "2026-01-31"),
                    FilterClause("warehouse_ids", FilterOperator.IN, [1]),
                )
            )
        )
    assert error.value.issue.code == "unsupported_filter"
