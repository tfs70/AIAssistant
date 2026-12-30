"""Safe translation from a validated Total Sale plan to legacy SP parameters.

The legacy procedure concatenates several parameter values into dynamic SQL.
This builder therefore serializes only bounded integer lists and emits ORDER BY
only from a fixed alias allowlist. Trusted user/tenant/employee scope is supplied
separately by the server-side authorization adapter.
"""

from dataclasses import dataclass
from datetime import date
from typing import Any, Mapping

from application.reporting.contracts import (
    FilterOperator,
    ReportQueryPlan,
    SortDirection,
)


@dataclass(frozen=True)
class TotalSaleReportAccessScope:
    """ERP scope resolved from the authenticated user, never from model output."""

    user_id: int
    tenant_ids: tuple[int, ...]
    sale_employee_ids: tuple[int, ...] = ()

    def __post_init__(self) -> None:
        if isinstance(self.user_id, bool) or not isinstance(self.user_id, int) or self.user_id <= 0:
            raise ValueError("A valid ERP user ID is required.")
        if not self.tenant_ids:
            raise ValueError("At least one authorized tenant is required.")
        if any(isinstance(value, bool) or not isinstance(value, int) or value <= 0 for value in self.tenant_ids):
            raise ValueError("Authorized tenant IDs must be positive integers.")
        if any(isinstance(value, bool) or not isinstance(value, int) or value <= 0 for value in self.sale_employee_ids):
            raise ValueError("Authorized sale employee IDs must be positive integers.")


_FILTER_PARAMETER_NAMES = {
    "product_ids": "ProductIds",
    "product_category_ids": "ProductCategoryIds",
    "customer_ids": "CustomerIds",
    "marketing_route_ids": "MarketingRouteIds",
    "line_ids": "LineIds",
    "employee_ids": "EmployeeIds",
    "marketer_ids": "MarketerIds",
    "attendant_ids": "AttendantIds",
    "supervisor_ids": "SupervisorIds",
    "sale_manager_ids": "SaleManagerIds",
    "assistance_ids": "AssistanceIds",
    "sale_invoice_document_status_ids": "SaleInvoiceDocumentStatusIds",
    "sale_return_document_status_ids": "SaleReturnDocumentStatusIds",
    "delivery_confirmation_document_status_ids": "DeliveryConfirmationDocumentStatusIds",
    "transaction_type_ids": "TransactionTypeIds",
}

_SORT_COLUMN_NAMES = {
    "document_date": "DocumentDate",
    "document_no": "DocumentNo",
    "transaction_type": "TransactionTypeCode",
    "product": "ProductCode",
    "product_category": "ProductCategoryCode",
    "customer": "CustomerCode",
    "warehouse": "WarehouseCode",
    "marketing_route": "MarketingRouteCode",
    "line": "LineCode",
    "marketer": "MarketerCode",
    "attendant": "AttendantCode",
    "supervisor": "SupervisorCode",
    "sale_manager": "SaleManagerCode",
    "assistance": "AssistanceCode",
    "document_status": "DocumentStatusCode",
    "delivery_confirmation_status": "DeliveryConfirmationDocumentStatusCode",
    "export_target": "ExportTargetTypeId",
    "invoice_action": "InvoiceActionTypeId",
    "sum_total_amount": "TotalAmount",
    "sum_gross_value": "GrossValue",
    "sum_discount_value": "DiscountValue",
    "sum_promotion_value": "PromotionValue",
    "sum_gross_value_after_discounts": "GrossValueAfterDiscountsValue",
    "sum_tax_value": "TaxValue",
    "sum_duty_value": "DutyValue",
    "sum_tax_and_duty_value": "TaxAndDutyValue",
    "sum_net_value": "NetValue",
    "sum_sale_invoice_net_weight": "SaleInvoiceNetWeight",
    "sum_sale_invoice_weight": "SaleInvoiceWeight",
    "sum_sale_invoice_volume": "SaleInvoiceVolume",
    "sum_sale_return_net_weight": "SaleReturnNetWeight",
    "sum_sale_return_weight": "SaleReturnWeight",
    "sum_sale_return_volume": "SaleReturnVolume",
    "sum_cash": "Cash",
    "sum_bank_receipt": "BankReceipt",
    "sum_cheque": "Cheque",
    "sum_sale_invoice_remainder_value": "SaleInvoiceRemaindValue",
    "total_sum_of_modification_factors": "SumOfModificationFactors",
}


def _iso_date(value: Any, field_name: str) -> str:
    if isinstance(value, date):
        return value.isoformat()
    if isinstance(value, str):
        try:
            return date.fromisoformat(value).isoformat()
        except ValueError:
            pass
    raise ValueError(f"{field_name} must be a valid ISO date.")


def _integer_csv(values: tuple[int, ...] | list[int], field_name: str) -> str:
    if not values:
        return ""
    if len(values) > 500:
        raise ValueError(f"{field_name} contains too many IDs.")
    if any(isinstance(value, bool) or not isinstance(value, int) or value <= 0 for value in values):
        raise ValueError(f"{field_name} must contain positive integer IDs.")
    return ",".join(str(value) for value in values)


def build_total_sale_procedure_parameters(
    plan: ReportQueryPlan,
    access_scope: TotalSaleReportAccessScope,
    language: str = "FA",
) -> Mapping[str, Any]:
    """Build the exact allowlisted parameter set for TotalSaleReport_HAMID."""
    if plan.report_id != "total-sale":
        raise ValueError("The query plan is not for the Total Sale report.")
    if language not in {"FA", "EN"}:
        raise ValueError("Report language must be FA or EN.")

    filters = {}
    for clause in plan.filters:
        if clause.filter_id in filters:
            raise ValueError("Duplicate Total Sale filters are not allowed.")
        filters[clause.filter_id] = clause

    allowed_filter_ids = {"from_date", "to_date", *_FILTER_PARAMETER_NAMES}
    if set(filters) - allowed_filter_ids:
        raise ValueError("One or more Total Sale filters are not allowed.")

    limit = 50 if plan.limit is None else plan.limit
    if isinstance(limit, bool) or not isinstance(limit, int) or not 1 <= limit <= 500:
        raise ValueError("Total Sale page size must be between 1 and 500.")
    if isinstance(plan.offset, bool) or not isinstance(plan.offset, int) or not 0 <= plan.offset <= 10_000_000:
        raise ValueError("Total Sale page offset is outside the allowed range.")

    from_clause = filters.get("from_date")
    to_clause = filters.get("to_date")
    if from_clause is None or from_clause.operator != FilterOperator.GTE:
        raise ValueError("A lower date bound is required.")
    if to_clause is None or to_clause.operator != FilterOperator.LTE:
        raise ValueError("An upper date bound is required.")

    tenant_ids_csv = _integer_csv(access_scope.tenant_ids, "TenantIds")
    if len(tenant_ids_csv) > 200:
        raise ValueError("Authorized tenant IDs exceed the stored procedure parameter size.")

    parameters: dict[str, Any] = {
        "UserId": access_scope.user_id,
        "TenantIds": tenant_ids_csv,
        "SaleEmployeeIds": _integer_csv(access_scope.sale_employee_ids, "SaleEmployeeIds"),
        "Condition": None,
        "ChangeFilterDate": 1,
        "FromDate": _iso_date(from_clause.value, "from_date"),
        "ToDate": _iso_date(to_clause.value, "to_date"),
        "Fetch": limit,
        "Skip": plan.offset,
        "Order": "ProductCode",
        "Lang": language,
        "WithPaging": True,
    }

    for filter_id, parameter_name in _FILTER_PARAMETER_NAMES.items():
        clause = filters.get(filter_id)
        if clause is None:
            parameters[parameter_name] = None
            continue
        if clause.operator != FilterOperator.IN or not isinstance(clause.value, (tuple, list)):
            raise ValueError(f"{filter_id} must be an IN filter.")
        parameters[parameter_name] = _integer_csv(clause.value, filter_id)

    if plan.sort:
        sort_parts = []
        for clause in plan.sort:
            column = _SORT_COLUMN_NAMES.get(clause.field_id)
            if column is None:
                raise ValueError("The requested sort field is not supported by the stored procedure.")
            if clause.direction not in {SortDirection.ASC, SortDirection.DESC}:
                raise ValueError("The requested sort direction is not supported.")
            direction = "ASC" if clause.direction == SortDirection.ASC else "DESC"
            sort_parts.append(f"{column} {direction}")
        order_clause = ", ".join(sort_parts)
        if len(order_clause) > 60:
            raise ValueError("The requested sort expression exceeds the stored procedure limit.")
        parameters["Order"] = order_clause

    return parameters


def build_total_sale_summary_procedure_parameters(
    plan: ReportQueryPlan,
    access_scope: TotalSaleReportAccessScope,
    language: str = "FA",
    weight_unit: int = 1,
) -> Mapping[str, Any]:
    """Build the allowlisted parameter set for TotalSaleReportSum.

    The shared filters and trusted scope are intentionally produced by the
    detail-procedure mapper so both procedures always describe the same
    filtered population. Parameters supported only by the summary procedure
    receive the legacy ERP defaults until the detail procedure supports them.
    """
    if isinstance(weight_unit, bool) or not isinstance(weight_unit, int) or not 0 <= weight_unit <= 255:
        raise ValueError("Weight unit must be a valid SQL tinyint.")

    parameters = dict(
        build_total_sale_procedure_parameters(
            plan=plan,
            access_scope=access_scope,
            language=language,
        )
    )
    parameters.update(
        {
            "VendorId": 0,
            "WarehouseIds": None,
            "ExportTargetTypeIds": None,
            "InvoiceActionTypeIds": None,
            "ExportedStatus": 2,
            "FilerPromissoryNoteSigned": 1,
            "WeightUnit": weight_unit,
        }
    )
    return parameters
