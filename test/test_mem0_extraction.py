from __future__ import annotations

import json
from urllib.error import HTTPError, URLError
from urllib.request import urlopen

import pytest

from module.mem0_memory_module import (
    MEM0_LLM_MODEL,
    OLLAMA_BASE_URL,
    add_memory,
    delete_user_memories,
    get_all_memories,
)


# This ID is reserved exclusively for the Mem0 extraction test.
TEST_USER_ID = "MEM0_EXTRACTION_QA"

TEST_MESSAGE = (
    "نام من نیلوفر است و کد پرسنلی من NOVA-6382 است. "
    "لطفاً این دو مورد را برای گفتگوهای بعدی به خاطر بسپار."
)


def _ensure_ollama_model_available() -> None:
    """Skip only when Ollama or the configured model is unavailable."""
    tags_url = f"{OLLAMA_BASE_URL.rstrip('/')}/api/tags"

    try:
        with urlopen(tags_url, timeout=3) as response:
            payload = json.loads(response.read().decode("utf-8"))
    except HTTPError as exc:
        pytest.fail(
            f"Ollama responded with HTTP {exc.code} while checking models."
        )
    except URLError as exc:
        pytest.skip(
            f"Ollama is unavailable at {OLLAMA_BASE_URL}: {exc.reason}"
        )
    except TimeoutError:
        pytest.skip(
            f"Ollama did not respond at {OLLAMA_BASE_URL} within 3 seconds."
        )

    models = payload.get("models", [])
    available_models = {
        item.get("name")
        for item in models
        if isinstance(item, dict)
    }

    if MEM0_LLM_MODEL not in available_models:
        pytest.skip(
            f"Configured Mem0 model {MEM0_LLM_MODEL!r} "
            f"is not available in Ollama. "
            f"Available models: {sorted(available_models)}"
        )


def _memory_text(item: dict) -> str:
    value = item.get("memory", "")
    return value if isinstance(value, str) else str(value)


def test_mem0_extracts_and_stores_user_facts() -> None:
    """Verify infer=True extracts and stores the expected facts."""
    _ensure_ollama_model_available()

    try:
        # Clean only this test's dedicated synthetic user.
        delete_user_memories(TEST_USER_ID)

        add_result = add_memory(
            TEST_USER_ID,
            TEST_MESSAGE,
            key="extraction_test",
            infer=True,
        )

        memories = get_all_memories(TEST_USER_ID)
        assert memories, (
            "Mem0 returned no stored memories after infer=True. "
            f"add_result={add_result!r}"
        )

        extracted_text = "\n".join(
            _memory_text(item) for item in memories
        ).casefold()

        assert "نیلوفر" in extracted_text, (
            "Mem0 did not preserve the user's name in extracted memories. "
            f"Memories: {memories!r}"
        )
        assert "nova-6382" in extracted_text, (
            "Mem0 did not preserve the user's personnel code "
            "in extracted memories. "
            f"Memories: {memories!r}"
        )

    finally:
        # Never leave synthetic test data in the persistent memory store.
        delete_user_memories(TEST_USER_ID)
