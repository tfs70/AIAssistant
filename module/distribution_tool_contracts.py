"""Distribution-domain metadata for tools exposed by the ERP MCP server.

Core orchestration consumes this metadata without depending on distribution
terminology. Add new MCP tools here before exposing them to the planner.
"""

from typing import Any


DISTRIBUTION_TOOL_CONTRACTS: dict[str, dict[str, Any]] = {
    "get_gross_average_metrics": {
        "enabled": True,
        "entity_type": "document",
        "capabilities": ["sales", "purchase"],
        "metrics": ["row_count", "average_quantity", "average_gross_amount", "total_weight", "total_volume"],
        "selection_guidance": "Aggregate average metrics for one document type: SaleInvoice or MarketerOrder.",
    },
    "get_products_purchase_orders": {
        "enabled": True,
        "entity_type": "product",
        "capabilities": ["purchase_orders"],
        "metrics": ["ordered_quantity"],
        "selection_guidance": "Products contained in purchase orders; not products actually purchased.",
    },
    "get_route_order_compliance": {
        "enabled": True,
        "entity_type": "route_order",
        "capabilities": ["route_compliance"],
        "metrics": ["inside_route_count", "outside_route_count", "inside_route_percentage", "outside_route_percentage"],
        "selection_guidance": "Compliance of marketer orders with planned visit routes.",
    },
    "get_top_distribution_returns": {
        "enabled": True,
        "entity_type": "distribution_return",
        "capabilities": ["distribution_returns"],
        "metrics": ["quantity", "amount", "weight", "volume"],
        "selection_guidance": "Rank distribution returns by a supported entity and measure.",
    },
    "get_top_marketers": {
        "enabled": True,
        "entity_type": "marketer",
        "capabilities": ["marketer_performance", "target_achievement"],
        "metrics": ["order_amount", "quantity", "weight", "volume", "target"],
        "selection_guidance": "Rank people/marketers. Use rankBy=Target for target achievement; never use for suppliers or products.",
    },
    "get_vendors_with_highest_delivery_delay": {
        "enabled": True,
        "entity_type": "supplier",
        "capabilities": ["supplier_delivery_performance"],
        "metrics": ["delayed_receipt_count", "total_delay_days", "maximum_delay_days"],
        "selection_guidance": "Rank suppliers by delivery delay; not purchase share.",
    },
    "get_top_purchased_products": {
        "enabled": True,
        "entity_type": "product",
        "capabilities": ["actual_purchases"],
        "metrics": ["purchase_quantity"],
        "selection_guidance": "Products actually purchased, not products merely ordered.",
    },
    "get_marketer_order_total_amount": {
        "enabled": True,
        "entity_type": "marketer_order",
        "capabilities": ["marketer_orders"],
        "metrics": ["total_amount"],
        "selection_guidance": "Total monetary amount of marketer orders; not sales invoices or marketer ranking.",
    },
    "get_marketer_order_count": {
        "enabled": True,
        "entity_type": "marketer_order",
        "capabilities": ["marketer_orders"],
        "metrics": ["order_count"],
        "selection_guidance": "Count marketer orders; not order amount or marketer ranking.",
    },
    "get_contract_purchase_order_price_mismatch": {
        "enabled": True,
        "entity_type": "product",
        "capabilities": ["purchase_contract_compliance"],
        "metrics": ["contract_price", "purchase_order_price", "price_difference"],
        "selection_guidance": "Find product-level differences between contract prices and purchase-order prices.",
    },
    "get_vendor_purchase_share": {
        "enabled": True,
        "entity_type": "supplier",
        "capabilities": ["supplier_purchase_share"],
        "metrics": ["purchase_share_percentage"],
        "selection_guidance": "Purchase share for explicitly named supplier(s) only. vendorNames is mandatory; never use for all suppliers, delivery delays, or marketers.",
    },
    "get_upcoming_purchase_orders": {
        "enabled": True,
        "entity_type": "purchase_order",
        "capabilities": ["upcoming_purchase_orders"],
        "metrics": ["upcoming_order_products"],
        "selection_guidance": "Products in confirmed purchase orders with transport dates within the requested upcoming period.",
    },
    "get_top_selling_products": {
        "enabled": True,
        "entity_type": "product",
        "capabilities": ["sales"],
        "metrics": ["sales_amount", "quantity", "weight", "volume"],
        "selection_guidance": "Rank products actually sold on sales invoices; not marketers, marketer orders, or purchases.",
    },
    "get_random_number": {
        "enabled": False,
        "entity_type": "utility",
        "capabilities": [],
        "metrics": [],
        "selection_guidance": "Test utility; excluded from the ERP assistant planner catalog.",
    },
    "get_odd_number": {
        "enabled": False,
        "entity_type": "utility",
        "capabilities": [],
        "metrics": [],
        "selection_guidance": "Test utility; excluded from the ERP assistant planner catalog.",
    },
}


def enrich_distribution_tool(tool: dict[str, Any]) -> dict[str, Any]:
    """Attach the domain contract to a normalized MCP tool definition."""
    contract = DISTRIBUTION_TOOL_CONTRACTS.get(tool["name"])

    if contract is None:
        raise ValueError(
            f"Tool '{tool['name']}' has no Distribution domain contract."
        )

    return {
        **tool,
        "domain_contract": contract,
    }
