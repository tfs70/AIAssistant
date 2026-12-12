import json
from unittest.mock import Mock

from module.decision_module import decide_route
from module.distribution_tool_contracts import (
    DISTRIBUTION_TOOL_CONTRACTS,
    enrich_distribution_tool,
)


def _model_response(value: dict) -> Mock:
    model = Mock()
    model.invoke.return_value = json.dumps(value, ensure_ascii=False)
    return model


def test_distribution_contracts_cover_every_live_domain_tool():
    expected_tools = {
        "get_gross_average_metrics",
        "get_products_purchase_orders",
        "get_route_order_compliance",
        "get_top_distribution_returns",
        "get_top_marketers",
        "get_vendors_with_highest_delivery_delay",
        "get_top_purchased_products",
        "get_marketer_order_total_amount",
        "get_marketer_order_count",
        "get_contract_purchase_order_price_mismatch",
        "get_vendor_purchase_share",
        "get_upcoming_purchase_orders",
        "get_top_selling_products",
    }

    assert expected_tools.issubset(DISTRIBUTION_TOOL_CONTRACTS)


def test_vendor_purchase_share_contract_is_specific_to_supplier_share():
    tool = enrich_distribution_tool({
        "name": "get_vendor_purchase_share",
        "description": "Returns supplier purchase share.",
        "input_schema": {"type": "object", "properties": {}},
    })

    contract = tool["domain_contract"]

    assert contract["entity_type"] == "supplier"
    assert contract["capabilities"] == ["supplier_purchase_share"]
    assert contract["metrics"] == ["purchase_share_percentage"]


def test_test_utility_tools_are_excluded_from_planner_catalog():
    router = _model_response({
        "route": "tool",
        "rag_query": None,
        "confidence": 0.95,
        "reason": "گزارش فروش",
    })
    planner = _model_response({
        "tool_calls": [{
            "name": "get_top_marketers",
            "arguments": {"rankBy": "Target"},
        }],
    })
    tools = [
        {
            "name": "get_top_marketers",
            "description": "Returns ranked marketers.",
            "input_schema": {
                "type": "object",
                "properties": {"rankBy": {"type": "string"}},
            },
        },
        {
            "name": "get_random_number",
            "description": "Generates a random number.",
            "input_schema": {
                "type": "object",
                "properties": {},
            },
        },
        {
            "name": "get_odd_number",
            "description": "Generates an odd number.",
            "input_schema": {
                "type": "object",
                "properties": {},
            },
        },
    ]
    diagnostics = {}

    result = decide_route(
        "فروش کدام ویزیتورها از هدفشان کمتر بوده؟",
        tools,
        model=router,
        planner_model=planner,
        diagnostics=diagnostics,
    )

    assert result["tool_calls"][0]["name"] == "get_top_marketers"
    assert diagnostics["excluded_tools"] == [
        "get_random_number",
        "get_odd_number",
    ]
    assert all(
        tool["name"] not in diagnostics["excluded_tools"]
        for tool in diagnostics["tool_catalog"]
    )
    assert "domain_contract" in planner.invoke.call_args.args[0]
    assert "target_achievement" in planner.invoke.call_args.args[0]


def test_distribution_tool_contracts_have_required_metadata():
    for name, contract in DISTRIBUTION_TOOL_CONTRACTS.items():
        assert isinstance(contract["enabled"], bool), name
        assert isinstance(contract["entity_type"], str), name
        assert isinstance(contract["capabilities"], list), name
        assert isinstance(contract["metrics"], list), name
        assert isinstance(contract["selection_guidance"], str), name
