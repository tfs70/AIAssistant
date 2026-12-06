from evaluation.run_routing_baseline import evaluate_route


def test_unimplemented_paths_are_not_scored():
    assert evaluate_route({}, "conversation_retrieval") is None
    assert evaluate_route({}, "user_memory") is None
    assert evaluate_route({}, "clarification") is None


def test_tool_route_requires_at_least_one_tool_call():
    assert evaluate_route(
        {
            "route": "tool",
            "tool_calls": [],
            "rag_query": None,
        },
        "erp_operation",
    ) is False


def test_rag_route_requires_a_query():
    assert evaluate_route(
        {
            "route": "rag",
            "tool_calls": [],
            "rag_query": None,
        },
        "knowledge_retrieval",
    ) is False


def test_combined_route_requires_tools_and_rag_query():
    assert evaluate_route(
        {
            "route": "tool_and_rag",
            "tool_calls": [{"name": "some_tool", "arguments": {}}],
            "rag_query": "راهنمای خرید",
        },
        "combined",
    ) is True


def test_out_of_scope_route_cannot_include_tools_or_rag():
    assert evaluate_route(
        {
            "route": "out_of_scope",
            "tool_calls": [],
            "rag_query": None,
        },
        "reject",
    ) is True



def test_greeting_is_handled_without_calling_the_model():
    from module.decision_module import decide_route

    class ExplodingModel:
        def invoke(self, prompt):
            raise AssertionError("Model must not be called for a greeting")

    result = decide_route("سلام، وقت بخیر", [], model=ExplodingModel())
    assert result["route"] == "chat"
    assert result["tool_calls"] == []

    acknowledgement = decide_route("ممنون، متوجه شدم", [], model=ExplodingModel())
    assert acknowledgement["route"] == "chat"


def test_unrelated_request_is_rejected_without_calling_the_model():
    from module.decision_module import decide_route

    class ExplodingModel:
        def invoke(self, prompt):
            raise AssertionError("Model must not be called out of scope")

    result = decide_route("فاصله زمین تا ماه چقدر است؟", [], model=ExplodingModel())
    assert result["route"] == "out_of_scope"
    assert result["tool_calls"] == []
    assert result["rag_query"] is None


def test_erp_request_is_not_rejected_by_scope_guard():
    from module.decision_module import _scope_guard

    assert _scope_guard("فروش کل شرکت در ماه گذشته چقدر بوده؟") is None


def test_validation_error_preserves_raw_route():
    from module.decision_module import DecisionValidationError

    error = DecisionValidationError("invalid tool", {"route": "tool"})
    assert error.raw_decision["route"] == "tool"



def test_expected_tool_selection_checks_tool_name_and_arguments():
    from evaluation.run_routing_baseline import evaluate_tool_selection

    expected = [{
        "name": "get_top_marketers",
        "arguments": {"rankBy": "Target"},
    }]

    assert evaluate_tool_selection({
        "tool_calls": [{
            "name": "get_top_marketers",
            "arguments": {"rankBy": "Target"},
        }],
    }, expected) is True

    assert evaluate_tool_selection({
        "tool_calls": [{
            "name": "get_vendor_purchase_share",
            "arguments": {"vendorNames": ["پارس"]},
        }],
    }, expected) is False

    assert evaluate_tool_selection({
        "tool_calls": [{
            "name": "get_top_marketers",
            "arguments": {"rankBy": "OrderAmount"},
        }],
    }, expected) is False


def test_expected_tool_selection_rejects_unexpected_extra_calls():
    from evaluation.run_routing_baseline import evaluate_tool_selection

    expected = [{"name": "get_vendors_with_highest_delivery_delay", "arguments": {}}]
    actual = {
        "tool_calls": [
            {"name": "get_vendors_with_highest_delivery_delay", "arguments": {}},
            {"name": "get_vendor_purchase_share", "arguments": {"vendorNames": ["پارس"]}},
        ],
    }

    assert evaluate_tool_selection(actual, expected) is False


def test_route_evaluation_fails_when_the_selected_tool_is_wrong():
    assert evaluate_route(
        {
            "route": "tool",
            "tool_calls": [{
                "name": "get_vendor_purchase_share",
                "arguments": {"vendorNames": ["پارس"]},
            }],
            "rag_query": None,
        },
        "erp_operation",
        [{
            "name": "get_vendors_with_highest_delivery_delay",
            "arguments": {},
        }],
    ) is False
