import json
from unittest.mock import Mock

import pytest

from module.decision_module import decide_route


TOOLS = [
    {
        "name": "GetActualPurchases",
        "description": "Returns products that were actually purchased.",
        "input_schema": {
            "type": "object",
            "properties": {
                "topCount": {"type": "integer"},
                "vendorNames": {
                    "type": "array",
                    "items": {"type": "string"},
                },
            },
            "required": [],
        },
    },
    {
        "name": "GetPurchaseOrders",
        "description": "Returns products in purchase orders, not actual purchases.",
        "input_schema": {
            "type": "object",
            "properties": {
                "topCount": {"type": "integer"},
            },
            "required": [],
        },
    },
]


def make_model_response(decision: dict) -> Mock:
    model = Mock()
    model.invoke.return_value = json.dumps(decision, ensure_ascii=False)
    return model


def test_greeting_routes_to_chat_without_model_calls():
    model = Mock(side_effect=AssertionError("Greeting must bypass the model"))

    result = decide_route(
        query="سلام، خوبی؟",
        available_tools=TOOLS,
        model=model,
        planner_model=model,
    )

    assert result["route"] == "chat"
    assert result["tool_calls"] == []
    model.invoke.assert_not_called()


def test_actual_purchases_selects_matching_tool():
    router = make_model_response({
        "route": "tool",
        "rag_query": None,
        "confidence": 0.95,
        "reason": "گزارش عملیاتی خرید",
    })
    planner = make_model_response({
        "tool_calls": [{
            "name": "GetActualPurchases",
            "arguments": {"topCount": 10},
        }],
    })

    result = decide_route(
        "ده محصولی که بیشترین خرید واقعی را داشته‌اند نشان بده",
        TOOLS,
        model=router,
        planner_model=planner,
    )

    assert result["route"] == "tool"
    assert result["tool_calls"][0]["name"] == "GetActualPurchases"


def test_purchase_orders_are_distinguished_from_actual_purchases():
    router = make_model_response({
        "route": "tool",
        "rag_query": None,
        "confidence": 0.94,
        "reason": "گزارش سفارش خرید",
    })
    planner = make_model_response({
        "tool_calls": [{
            "name": "GetPurchaseOrders",
            "arguments": {"topCount": 10},
        }],
    })

    result = decide_route(
        "ده محصول اول در سفارش‌های خرید را نشان بده",
        TOOLS,
        model=router,
        planner_model=planner,
    )

    assert result["tool_calls"][0]["name"] == "GetPurchaseOrders"


def test_document_question_routes_to_rag_without_tool_planning():
    router = make_model_response({
        "route": "rag",
        "rag_query": "شرایط و مراحل فرایند خرید",
        "confidence": 0.91,
        "reason": "پرسش درباره مستندات",
    })
    planner = Mock(side_effect=AssertionError("RAG-only must not plan tools"))

    result = decide_route(
        "شرایط و مراحل فرایند خرید در مستندات چیست؟",
        TOOLS,
        model=router,
        planner_model=planner,
    )

    assert result["route"] == "rag"
    assert result["rag_query"]
    planner.invoke.assert_not_called()


def test_combined_request_routes_then_plans_tools():
    router = make_model_response({
        "route": "tool_and_rag",
        "rag_query": "تعریف و معیارهای خرید واقعی",
        "confidence": 0.89,
        "reason": "نیازمند گزارش و مستندات",
    })
    planner = make_model_response({
        "tool_calls": [{
            "name": "GetActualPurchases",
            "arguments": {"topCount": 5},
        }],
    })

    result = decide_route(
        "پنج محصولی را که بیشترین خرید واقعی داشته‌اند پیدا کن و معیار تعریف خرید واقعی در مستندات را هم توضیح بده.",
        TOOLS,
        model=router,
        planner_model=planner,
    )

    assert result["route"] == "tool_and_rag"
    assert result["tool_calls"][0]["name"] == "GetActualPurchases"
    assert result["rag_query"]


def test_router_prompt_does_not_receive_tool_catalog():
    router = make_model_response({
        "route": "tool",
        "rag_query": None,
        "confidence": 0.90,
        "reason": "درخواست عملیاتی",
    })
    planner = make_model_response({"tool_calls": [{
        "name": "GetActualPurchases",
        "arguments": {},
    }]})

    decide_route(
        "محصولات خریداری‌شده را نشان بده",
        TOOLS,
        model=router,
        planner_model=planner,
    )

    route_prompt = router.invoke.call_args.args[0]
    planner_prompt = planner.invoke.call_args.args[0]

    assert "فهرست ابزارهای موجود در MCP" not in route_prompt
    assert "GetActualPurchases" not in route_prompt
    assert "GetActualPurchases" in planner_prompt
    assert "vendorNames" in planner_prompt
    assert "وجود هم‌زمان کلمات عملیاتی و مستنداتی کافی نیست" in route_prompt
    assert "فقط وقتی مجاز است" in route_prompt
    assert "هرگز برای RAG ابزار نساز" in planner_prompt
    assert "search_wiki" in planner_prompt


def test_planner_does_not_accept_unknown_tool():
    router = make_model_response({
        "route": "tool",
        "rag_query": None,
        "confidence": 0.99,
        "reason": "درخواست عملیاتی",
    })
    planner = make_model_response({
        "tool_calls": [{
            "name": "HardcodedOrUnknownTool",
            "arguments": {},
        }],
    })

    with pytest.raises(ValueError, match="Unknown tool"):
        decide_route(
            "اطلاعات خرید را بده",
            TOOLS,
            model=router,
            planner_model=planner,
        )


def test_router_rejects_malformed_json():
    router = Mock()
    router.invoke.return_value = "این پاسخ JSON معتبر نیست"

    with pytest.raises(ValueError, match="invalid JSON"):
        decide_route(
            "اطلاعات خرید را بده",
            TOOLS,
            model=router,
            planner_model=Mock(),
        )


def test_tool_route_without_tool_calls_is_rejected():
    router = make_model_response({
        "route": "tool",
        "rag_query": None,
        "confidence": 0.9,
        "reason": "درخواست عملیاتی",
    })
    planner = make_model_response({"tool_calls": []})

    with pytest.raises(ValueError, match="requires tool calls"):
        decide_route(
            "اطلاعات خرید را بده",
            TOOLS,
            model=router,
            planner_model=planner,
        )



def test_planner_retries_unknown_tool_with_validation_feedback():
    router = make_model_response({
        "route": "tool",
        "rag_query": None,
        "confidence": 0.95,
        "reason": "درخواست عملیاتی",
    })
    planner = Mock()
    planner.invoke.side_effect = [
        json.dumps({"tool_calls": [{
            "name": "search_wiki",
            "arguments": {},
        }]}),
        json.dumps({"tool_calls": [{
            "name": "GetActualPurchases",
            "arguments": {"topCount": 5},
        }]}),
    ]

    result = decide_route(
        "پنج کالای دارای بیشترین خرید واقعی را نشان بده",
        TOOLS,
        model=router,
        planner_model=planner,
    )

    assert result["tool_calls"][0]["name"] == "GetActualPurchases"
    assert planner.invoke.call_count == 2
    assert "Unknown tool selected by the model" in planner.invoke.call_args_list[1].args[0]


def test_planner_retries_invalid_argument_name_with_schema_feedback():
    router = make_model_response({
        "route": "tool",
        "rag_query": None,
        "confidence": 0.95,
        "reason": "درخواست عملیاتی",
    })
    planner = Mock()
    planner.invoke.side_effect = [
        json.dumps({"tool_calls": [{
            "name": "GetActualPurchases",
            "arguments": {"brandNames": ["بهار"]},
        }]}),
        json.dumps({"tool_calls": [{
            "name": "GetActualPurchases",
            "arguments": {"topCount": 5},
        }]}),
    ]

    result = decide_route(
        "پنج کالای دارای بیشترین خرید واقعی را نشان بده",
        TOOLS,
        model=router,
        planner_model=planner,
    )

    assert result["tool_calls"][0]["arguments"] == {"topCount": 5}
    assert planner.invoke.call_count == 2
    assert "Unknown arguments" in planner.invoke.call_args_list[1].args[0]
