import json
from pathlib import Path

import pytest


DATASET_PATH = (
    Path(__file__).resolve().parents[1]
    / "evaluation"
    / "datasets"
    / "distribution_v3.jsonl"
)

VALID_SCOPES = {"in_scope", "out_of_scope"}
VALID_CLARIFICATION = {"none", "required"}
VALID_PATHS = {
    "erp_operation",
    "knowledge_retrieval",
    "conversation_retrieval",
    "user_memory",
    "combined",
    "clarification",
    "greeting",
    "reject",
}


@pytest.fixture(scope="module")
def dataset() -> list[dict]:
    with DATASET_PATH.open("r", encoding="utf-8") as file:
        return [
            json.loads(line)
            for line in file
            if line.strip()
        ]


def test_dataset_is_not_empty(dataset: list[dict]) -> None:
    assert dataset


def test_dataset_ids_are_unique(dataset: list[dict]) -> None:
    ids = [case["id"] for case in dataset]
    assert len(ids) == len(set(ids))


@pytest.mark.parametrize(
    "field",
    [
        "id",
        "query",
        "expected_scope",
        "expected_path",
        "expected_capability",
        "expected_sources",
        "clarification",
    ],
)
def test_every_case_has_required_fields(
    dataset: list[dict],
    field: str,
) -> None:
    for case in dataset:
        assert field in case, f"{case.get('id', '<unknown>')}: missing {field}"


def test_dataset_values_follow_the_contract(
    dataset: list[dict],
) -> None:
    for case in dataset:
        assert case["expected_scope"] in VALID_SCOPES
        assert case["expected_path"] in VALID_PATHS
        assert case["clarification"] in VALID_CLARIFICATION
        assert isinstance(case["expected_sources"], list)
        assert isinstance(case["query"], str) and case["query"].strip()


def test_sales_and_purchase_analytics_scenarios_are_covered(
    dataset: list[dict],
) -> None:
    cases_by_id = {case["id"]: case for case in dataset}

    expected_capabilities = {
        **{f"DIST-{number:03d}": "sales" for number in (31, 32, 33, 34, 40, 41)},
        **{f"DIST-{number:03d}": "purchase" for number in (35, 36, 37, 38, 39, 42)},
    }

    for case_id, capability in expected_capabilities.items():
        assert case_id in cases_by_id
        assert cases_by_id[case_id]["expected_path"] == "erp_operation"
        assert cases_by_id[case_id]["expected_capability"] == capability
        assert cases_by_id[case_id]["expected_sources"] == ["erp"]



def test_expected_tool_calls_follow_the_contract(dataset: list[dict]) -> None:
    for case in dataset:
        if "expected_tool_calls" not in case:
            continue

        expected_calls = case["expected_tool_calls"]
        assert isinstance(expected_calls, list) and expected_calls, case["id"]

        for expected_call in expected_calls:
            assert isinstance(expected_call.get("name"), str)
            assert expected_call["name"]
            assert isinstance(expected_call.get("arguments", {}), dict)


def test_supplier_and_marketer_cases_have_explicit_tool_expectations(
    dataset: list[dict],
) -> None:
    cases_by_id = {case["id"]: case for case in dataset}

    expected = {
        "DIST-004": "get_top_marketers",
        "DIST-007": "get_vendors_with_highest_delivery_delay",
        "DIST-008": "get_vendor_purchase_share",
        "DIST-037": "get_vendor_purchase_share",
    }

    for case_id, tool_name in expected.items():
        assert cases_by_id[case_id]["expected_tool_calls"][0]["name"] == tool_name
