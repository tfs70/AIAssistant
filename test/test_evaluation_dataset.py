import json
from pathlib import Path

import pytest


DATASET_PATH = (
    Path(__file__).resolve().parents[1]
    / "evaluation"
    / "datasets"
    / "distribution_v1.jsonl"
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
