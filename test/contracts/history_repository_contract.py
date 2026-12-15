"""Reusable conformance tests for ConversationHistoryRepository adapters.

Adapter-specific test modules should subclass HistoryRepositoryContract and provide
the fixtures documented below. The fixture must return a fresh repository with an
active conversation owned by access_context already created.
"""

import asyncio

import pytest

from data_contracts.errors import RepositoryConflictError, RepositoryValidationError


class HistoryRepositoryContract:
    """Shared behavioral contract for every ConversationHistoryRepository adapter.

    Required fixtures:
    - history_repository: a fresh repository with one active conversation.
    - access_context: the trusted owner of that conversation.
    - message_factory: callable returning a valid MessageRecord for that conversation.
    """

    def test_append_message_returns_same_record_for_identical_retry(
        self, history_repository, access_context, message_factory
    ):
        message = message_factory()

        first = asyncio.run(
            history_repository.append_message(message, access_context, "contract-key")
        )
        retry = asyncio.run(
            history_repository.append_message(message, access_context, "contract-key")
        )

        assert first == message
        assert retry == first

    def test_append_message_rejects_reused_key_with_different_message(
        self, history_repository, access_context, message_factory
    ):
        first = message_factory()
        changed = message_factory(message_id="different-message")

        asyncio.run(
            history_repository.append_message(first, access_context, "contract-key")
        )

        with pytest.raises(RepositoryConflictError):
            asyncio.run(
                history_repository.append_message(
                    changed, access_context, "contract-key"
                )
            )

    def test_append_message_rejects_same_message_id_with_different_key(
        self, history_repository, access_context, message_factory
    ):
        message = message_factory()

        asyncio.run(
            history_repository.append_message(message, access_context, "first-key")
        )

        with pytest.raises(RepositoryConflictError):
            asyncio.run(
                history_repository.append_message(message, access_context, "second-key")
            )

    def test_append_message_rejects_owner_mismatch(
        self, history_repository, access_context, message_factory
    ):
        message = message_factory(user_id="another-user")

        with pytest.raises(RepositoryValidationError):
            asyncio.run(
                history_repository.append_message(
                    message, access_context, "wrong-owner-key"
                )
            )
