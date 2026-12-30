import pytest

from application.reporting import (
    FilterClause,
    FilterOperator,
    ReportChartType,
    ReportQueryPlan,
    SortClause,
    SortDirection,
)
from application.reporting.reports.total_sale_query import (
    TotalSaleReportAccessScope,
    build_total_sale_procedure_parameters,
)


def _plan(**overrides):
    values = {
        "report_id": "total-sale",
        "metric_ids": ("sum_net_value",),
        "dimension_ids": ("product",),
        "filters": (
            FilterClause("from_date", FilterOperator.GTE, "2026-01-01"),
            FilterClause("to_date", FilterOperator.LTE, "2026-01-31"),
            FilterClause("product_ids", FilterOperator.IN, [10, 20]),
        ),
        "sort": (SortClause("product", SortDirection.ASC),),
        "limit": 25,
        "offset": 50,
        "chart_type": ReportChartType.TABLE,
    }
    values.update(overrides)
    return ReportQueryPlan(**values)


def test_builds_only_allowlisted_parameters_and_trusted_scope():
    scope = TotalSaleReportAccessScope(
        user_id=12,
        tenant_ids=(3, 4),
        sale_employee_ids=(101, 102),
    )

    parameters = build_total_sale_procedure_parameters(_plan(), scope)

    assert parameters["UserId"] == 12
    assert parameters["TenantIds"] == "3,4"
    assert parameters["SaleEmployeeIds"] == "101,102"
    assert parameters["ProductIds"] == "10,20"
    assert parameters["FromDate"] == "2026-01-01"
    assert parameters["ToDate"] == "2026-01-31"
    assert parameters["Fetch"] == 25
    assert parameters["Skip"] == 50
    assert parameters["Order"] == "ProductCode ASC"
    assert parameters["Condition"] is None
    assert "WarehouseIds" not in parameters
    assert "ExportTargetTypeIds" not in parameters


def test_does_not_accept_scope_from_report_filters():
    scope = TotalSaleReportAccessScope(user_id=12, tenant_ids=(3,))
    plan = _plan(
        filters=(
            FilterClause("from_date", FilterOperator.GTE, "2026-01-01"),
            FilterClause("to_date", FilterOperator.LTE, "2026-01-31"),
            FilterClause("tenant_ids", FilterOperator.IN, [999]),
        )
    )

    with pytest.raises(ValueError, match="not allowed"):
        build_total_sale_procedure_parameters(plan, scope)


def test_rejects_invalid_or_empty_tenant_scope():
    with pytest.raises(ValueError, match="authorized tenant"):
        TotalSaleReportAccessScope(user_id=12, tenant_ids=())


def test_rejects_tenant_scope_that_would_be_truncated_by_legacy_parameter():
    scope = TotalSaleReportAccessScope(user_id=12, tenant_ids=tuple(range(1, 100)))
    with pytest.raises(ValueError, match="parameter size"):
        build_total_sale_procedure_parameters(_plan(), scope)


def test_rejects_non_integer_ids_before_legacy_dynamic_sql():
    scope = TotalSaleReportAccessScope(user_id=12, tenant_ids=(3,))
    plan = _plan(
        filters=(
            FilterClause("from_date", FilterOperator.GTE, "2026-01-01"),
            FilterClause("to_date", FilterOperator.LTE, "2026-01-31"),
            FilterClause("product_ids", FilterOperator.IN, ["1) OR 1=1--"]),
        )
    )

    with pytest.raises(ValueError, match="positive integer IDs"):
        build_total_sale_procedure_parameters(plan, scope)


def test_rejects_unmapped_sort_field():
    scope = TotalSaleReportAccessScope(user_id=12, tenant_ids=(3,))
    plan = _plan(sort=(SortClause("not_a_column", SortDirection.ASC),))

    with pytest.raises(ValueError, match="sort field"):
        build_total_sale_procedure_parameters(plan, scope)


def test_rejects_unsupported_report_and_language():
    scope = TotalSaleReportAccessScope(user_id=12, tenant_ids=(3,))
    with pytest.raises(ValueError, match="not for the Total Sale"):
        build_total_sale_procedure_parameters(_plan(report_id="other"), scope)
    with pytest.raises(ValueError, match="language"):
        build_total_sale_procedure_parameters(_plan(), scope, language="XX")
