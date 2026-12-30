"""Approved semantic definition for the Persis Total Sale report.

Only fields confirmed by the supplied TotalSaleReportVM, SumTotalSaleReportVM,
and the inspected TotalSaleReport_HAMID procedure signature are exposed here.
Tenant and sale-employee scope are deliberately absent: they must be resolved
by trusted server-side authorization, never by the model.
"""

from application.reporting.contracts import (
    FilterDefinition,
    FilterOperator,
    FilterValueType,
    ReportChartType,
    ReportDefinition,
)
from application.reporting.registry import StaticSemanticRegistry


def _id_filter(filter_id: str, label: str) -> FilterDefinition:
    return FilterDefinition(
        filter_id=filter_id,
        label=label,
        value_type=FilterValueType.INTEGER,
        allowed_operators=frozenset({FilterOperator.IN}),
        max_values=500,
    )


TOTAL_SALE_REPORT = ReportDefinition(
    report_id="total-sale",
    label="گزارش فروش کل",
    description="گزارش جزئیات فروش به همراه جمع کل مقادیر تمام رکوردهای منطبق با فیلترها.",
    provider_query_id="persis.total_sale.v1",
    metrics=frozenset(
        {
            "sum_total_amount",
            "sum_gross_value",
            "sum_discount_value",
            "sum_promotion_value",
            "sum_gross_value_after_discounts",
            "sum_tax_value",
            "sum_duty_value",
            "sum_tax_and_duty_value",
            "sum_net_value",
            "sum_sale_invoice_net_weight",
            "sum_sale_invoice_weight",
            "sum_sale_invoice_volume",
            "sum_sale_return_net_weight",
            "sum_sale_return_weight",
            "sum_sale_return_volume",
            "sum_cash",
            "sum_bank_receipt",
            "sum_cheque",
            "sum_sale_invoice_remainder_value",
            "total_sum_of_modification_factors",
        }
    ),
    dimensions=frozenset(
        {
            "document_date",
            "document_no",
            "transaction_type",
            "product",
            "product_category",
            "customer",
            "warehouse",
            "marketing_route",
            "line",
            "marketer",
            "attendant",
            "supervisor",
            "sale_manager",
            "assistance",
            "document_status",
            "delivery_confirmation_status",
            "export_target",
            "invoice_action",
        }
    ),
    filters={
        "from_date": FilterDefinition(
            filter_id="from_date",
            label="از تاریخ",
            value_type=FilterValueType.DATE,
            allowed_operators=frozenset({FilterOperator.GTE}),
            required=True,
        ),
        "to_date": FilterDefinition(
            filter_id="to_date",
            label="تا تاریخ",
            value_type=FilterValueType.DATE,
            allowed_operators=frozenset({FilterOperator.LTE}),
            required=True,
        ),
        "product_ids": _id_filter("product_ids", "کالاها"),
        "product_category_ids": _id_filter("product_category_ids", "گروه‌های کالا"),
        "customer_ids": _id_filter("customer_ids", "مشتریان"),
        "marketing_route_ids": _id_filter("marketing_route_ids", "مسیرهای بازاریابی"),
        "line_ids": _id_filter("line_ids", "لاین‌ها"),
        "employee_ids": _id_filter("employee_ids", "کارمندان"),
        "marketer_ids": _id_filter("marketer_ids", "بازاریاب‌ها"),
        "attendant_ids": _id_filter("attendant_ids", "مهمانداران"),
        "supervisor_ids": _id_filter("supervisor_ids", "سرپرستان"),
        "sale_manager_ids": _id_filter("sale_manager_ids", "مدیران فروش"),
        "assistance_ids": _id_filter("assistance_ids", "معاونان"),
        "sale_invoice_document_status_ids": _id_filter(
            "sale_invoice_document_status_ids", "وضعیت اسناد فاکتور فروش"
        ),
        "sale_return_document_status_ids": _id_filter(
            "sale_return_document_status_ids", "وضعیت اسناد برگشت از فروش"
        ),
        "delivery_confirmation_document_status_ids": _id_filter(
            "delivery_confirmation_document_status_ids", "وضعیت تأیید تحویل"
        ),
        "transaction_type_ids": _id_filter(
            "transaction_type_ids", "انواع تراکنش"
        ),
    },
    chart_types=frozenset(
        {
            ReportChartType.KPI,
            ReportChartType.TABLE,
            ReportChartType.LINE,
            ReportChartType.BAR,
            ReportChartType.PIE,
        }
    ),
    default_limit=50,
    max_limit=500,
)


def create_total_sale_registry() -> StaticSemanticRegistry:
    """Create a registry containing the approved Total Sale report."""
    return StaticSemanticRegistry({TOTAL_SALE_REPORT.report_id: TOTAL_SALE_REPORT})
