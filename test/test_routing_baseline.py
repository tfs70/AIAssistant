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
