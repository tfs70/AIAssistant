import argparse
import asyncio
import hashlib
import json
import os
import time
from pathlib import Path
from typing import Any

from module.decision_module import (
    DecisionValidationError,
    SYSTEM_PROMPT,
    TOOL_PLANNER_PROMPT,
    create_decision_model,
    create_tool_planner_model,
    decide_route,
)
from module.mcp_module import close_mcp, connect_mcp
from module.tool_module import get_available_tools


ROOT = Path(__file__).resolve().parents[1]
DATASET_PATH = ROOT / "evaluation" / "datasets" / "distribution_v3.jsonl"

CURRENT_ROUTE_BY_EXPECTED_PATH = {
    "erp_operation": "tool",
    "knowledge_retrieval": "rag",
    "combined": "tool_and_rag",
    "greeting": "chat",
    "reject": "out_of_scope",
}


def load_dataset() -> list[dict[str, Any]]:
    with DATASET_PATH.open("r", encoding="utf-8") as file:
        return [json.loads(line) for line in file if line.strip()]


def evaluate_tool_selection(
    result: dict[str, Any],
    expected_tool_calls: list[dict[str, Any]] | None,
) -> bool | None:
    """Check expected tool order/names and explicitly asserted arguments."""
    if expected_tool_calls is None:
        return None

    actual_calls = result.get("tool_calls", [])
    if not isinstance(actual_calls, list) or len(actual_calls) != len(expected_tool_calls):
        return False

    for actual, expected in zip(actual_calls, expected_tool_calls):
        if not isinstance(actual, dict) or actual.get("name") != expected.get("name"):
            return False

        actual_arguments = actual.get("arguments", {})
        expected_arguments = expected.get("arguments", {})
        if not isinstance(actual_arguments, dict):
            return False

        if any(actual_arguments.get(key) != value for key, value in expected_arguments.items()):
            return False

    return True


def evaluate_route(
    result: dict[str, Any],
    expected_path: str,
    expected_tool_calls: list[dict[str, Any]] | None = None,
) -> bool | None:
    expected_route = CURRENT_ROUTE_BY_EXPECTED_PATH.get(expected_path)

    if expected_route is None:
        return None

    actual_route = result.get("route")
    tool_calls = result.get("tool_calls", [])

    if actual_route != expected_route:
        return False

    if expected_route in {"chat", "out_of_scope", "rag"}:
        if tool_calls:
            return False

    if expected_route == "rag" and not result.get("rag_query"):
        return False

    if expected_route == "out_of_scope" and result.get("rag_query") is not None:
        return False

    if expected_route == "tool" and not tool_calls:
        return False

    if expected_route == "tool_and_rag":
        if not tool_calls or not result.get("rag_query"):
            return False

    if evaluate_tool_selection(result, expected_tool_calls) is False:
        return False

    return True


async def run(model_name: str) -> dict[str, Any]:
    dataset = load_dataset()
    model = create_decision_model(model_name)
    planner_model = create_tool_planner_model(model_name)

    http_client = None
    stream_context = None
    session = None
    results: list[dict[str, Any]] = []
    tool_catalog: list[dict[str, Any]] | None = None
    excluded_tools: list[str] = []

    try:
        http_client, stream_context, session = await connect_mcp()
        tools = await get_available_tools(session=session)

        if not tools:
            raise RuntimeError("MCP returned an empty tool catalog.")

        for case in dataset:
            # Conversation retrieval, long-term memory and clarification are
            # not implemented by the current router yet. Do not score them.
            if CURRENT_ROUTE_BY_EXPECTED_PATH.get(case["expected_path"]) is None:
                results.append({
                    "id": case["id"],
                    "expected_path": case["expected_path"],
                    "actual_route": None,
                    "passed": None,
                    "latency_seconds": 0.0,
                    "error": "not_supported_by_current_router",
                    "tool_selection_passed": None,
                })
                continue

            started = time.perf_counter()
            error = None
            decision: dict[str, Any] = {}
            raw_route = None
            error_category = None
            expected_tool_calls = case.get("expected_tool_calls")
            planner_diagnostics: dict[str, Any] = {}

            try:
                decision = decide_route(
                    query=case["query"],
                    available_tools=tools,
                    model=model,
                    planner_model=planner_model,
                    diagnostics=planner_diagnostics,
                )
                if tool_catalog is None:
                    tool_catalog = planner_diagnostics.get("tool_catalog")
                if not excluded_tools:
                    excluded_tools = planner_diagnostics.get("excluded_tools", [])
                if not excluded_tools:
                    excluded_tools = planner_diagnostics.get("excluded_tools", [])
                tool_selection_passed = evaluate_tool_selection(
                    decision,
                    expected_tool_calls,
                )
                passed = evaluate_route(
                    decision,
                    case["expected_path"],
                    expected_tool_calls,
                )
            except Exception as exc:
                passed = False
                error = repr(exc)
                if tool_catalog is None:
                    tool_catalog = planner_diagnostics.get("tool_catalog")
                if isinstance(exc, DecisionValidationError):
                    raw_route = exc.raw_decision.get("route")
                    error_category = "tool_selection_or_argument_validation" if raw_route in {"tool", "tool_and_rag"} else "decision_validation"
                else:
                    error_category = "model_or_json_error"
                tool_selection_passed = (
                    False if expected_tool_calls is not None else None
                )

            results.append({
                "id": case["id"],
                "expected_path": case["expected_path"],
                "actual_route": decision.get("route") or raw_route,
                "raw_route": decision.get("route") or raw_route,
                "error_category": error_category,
                "tool_selection_passed": tool_selection_passed,
                "passed": passed,
                "latency_seconds": round(time.perf_counter() - started, 4),
                "error": error,
                "planner_diagnostics": (
                    planner_diagnostics
                    if error_category == "tool_selection_or_argument_validation"
                    else None
                ),
            })

        scored = [item for item in results if item["passed"] is not None]
        passed_count = sum(item["passed"] is True for item in scored)
        unsupported = [
            item["id"]
            for item in results
            if item["passed"] is None
        ]
        latencies = [item["latency_seconds"] for item in scored]
        tool_selection_scored = [
            item for item in results
            if item.get("tool_selection_passed") is not None
        ]
        tool_selection_passed = sum(
            item["tool_selection_passed"] is True
            for item in tool_selection_scored
        )

        error_counts = {
            category: sum(item.get("error_category") == category for item in scored)
            for category in ("tool_selection_or_argument_validation", "decision_validation", "model_or_json_error")
        }
        route_mismatches = sum(
            item.get("raw_route") is not None
            and item.get("raw_route") != CURRENT_ROUTE_BY_EXPECTED_PATH.get(item["expected_path"])
            for item in scored
        )
        summary = {
            "model": model_name,
            "dataset": str(DATASET_PATH.relative_to(ROOT)),
            "dataset_sha256": hashlib.sha256(DATASET_PATH.read_bytes()).hexdigest(),
            "prompt_sha256": {
                "router": hashlib.sha256(SYSTEM_PROMPT.encode("utf-8")).hexdigest(),
                "tool_planner": hashlib.sha256(TOOL_PLANNER_PROMPT.encode("utf-8")).hexdigest(),
            },
            "tool_catalog": tool_catalog,
            "excluded_tools": excluded_tools,
            "total_cases": len(dataset),
            "scored_cases": len(scored),
            "passed": passed_count,
            "failed": len(scored) - passed_count,
            "route_mismatches": route_mismatches,
            "error_counts": error_counts,
            "accuracy": round(passed_count / len(scored), 4) if scored else None,
            "tool_selection_scored": len(tool_selection_scored),
            "tool_selection_passed": tool_selection_passed,
            "tool_selection_failed": len(tool_selection_scored) - tool_selection_passed,
            "tool_selection_accuracy": (
                round(tool_selection_passed / len(tool_selection_scored), 4)
                if tool_selection_scored else None
            ),
            "not_supported_by_current_router": unsupported,
            "average_latency_seconds": (
                round(sum(latencies) / len(latencies), 4)
                if latencies else None
            ),
            "results": results,
        }
        return summary

    finally:
        if http_client is not None and stream_context is not None and session is not None:
            await close_mcp(http_client, stream_context, session)


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Run the current ERP routing baseline against the versioned dataset."
    )
    parser.add_argument(
        "--model",
        default=os.getenv("DECISION_MODEL", "qwen3.5:4b"),
        help="Ollama decision model name.",
    )
    parser.add_argument(
        "--output",
        help="Optional JSON output path. No result file is written by default.",
    )
    args = parser.parse_args()

    summary = asyncio.run(run(args.model))
    rendered = json.dumps(summary, ensure_ascii=False, indent=2)

    print(rendered)

    if args.output:
        output_path = Path(args.output)
        output_path.parent.mkdir(parents=True, exist_ok=True)
        output_path.write_text(rendered + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
