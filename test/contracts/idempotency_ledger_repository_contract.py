"""Reusable conformance tests for IdempotencyLedgerRepository adapters."""

import asyncio
from dataclasses import replace
import pytest

from data_contracts.errors import (
    RepositoryConflictError,
    RepositoryNotFoundError,
    RepositoryValidationError,
)
from data_contracts.models import IdempotencyStatus


class IdempotencyLedgerRepositoryContract:
    """Shared behavioral contract for every IdempotencyLedgerRepository adapter.

    Required fixtures:
    - idempotency_ledger_repository: an empty ledger adapter.
    - access_context: trusted owner context.
    - idempotency_record_factory: callable returning a valid pending record.
    """

    def test_reserve_returns_same_record_for_identical_retry(
        self, idempotency_ledger_repository, access_context, idempotency_record_factory
    ):
        record = idempotency_record_factory()

        first = asyncio.run(idempotency_ledger_repository.reserve(record, access_context))
        retry = asyncio.run(idempotency_ledger_repository.reserve(record, access_context))

        assert first == record
        assert retry == first
        assert retry.status is IdempotencyStatus.PENDING

    def test_same_key_with_different_payload_hash_conflicts(
        self, idempotency_ledger_repository, access_context, idempotency_record_factory
    ):
        record = idempotency_record_factory()
        changed = replace(record, payload_hash="sha256:other")

        asyncio.run(idempotency_ledger_repository.reserve(record, access_context))

        with pytest.raises(RepositoryConflictError):
            asyncio.run(idempotency_ledger_repository.reserve(changed, access_context))

    def test_same_message_id_with_different_key_conflicts(
        self, idempotency_ledger_repository, access_context, idempotency_record_factory
    ):
        record = idempotency_record_factory()
        changed = replace(record, idempotency_key="another-key")

        asyncio.run(idempotency_ledger_repository.reserve(record, access_context))

        with pytest.raises(RepositoryConflictError):
            asyncio.run(idempotency_ledger_repository.reserve(changed, access_context))

    def test_reservation_rejects_empty_idempotency_key(
        self, idempotency_ledger_repository, access_context, idempotency_record_factory
    ):
        record = idempotency_record_factory()
        invalid = replace(record, idempotency_key=" ")

        with pytest.raises(RepositoryValidationError):
            asyncio.run(idempotency_ledger_repository.reserve(invalid, access_context))

    def test_reservation_rejects_non_pending_initial_status(
        self, idempotency_ledger_repository, access_context, idempotency_record_factory
    ):
        record = idempotency_record_factory()
        invalid = replace(record, status=IdempotencyStatus.COMPLETED)

        with pytest.raises(RepositoryValidationError):
            asyncio.run(idempotency_ledger_repository.reserve(invalid, access_context))

    def test_reservation_rejects_owner_mismatch(
        self, idempotency_ledger_repository, access_context, idempotency_record_factory
    ):
        record = idempotency_record_factory(user_id="another-user")

        with pytest.raises(RepositoryValidationError):
            asyncio.run(idempotency_ledger_repository.reserve(record, access_context))

    def test_same_key_is_independent_between_conversations(
        self, idempotency_ledger_repository, access_context, idempotency_record_factory
    ):
        first = idempotency_record_factory()
        second = replace(first, conversation_id="conversation-2", message_id="message-2")

        asyncio.run(idempotency_ledger_repository.reserve(first, access_context))
        result = asyncio.run(idempotency_ledger_repository.reserve(second, access_context))

        assert result == second

    def test_mark_completed_is_idempotent(
        self, idempotency_ledger_repository, access_context, idempotency_record_factory
    ):
        record = idempotency_record_factory()
        asyncio.run(idempotency_ledger_repository.reserve(record, access_context))

        first = asyncio.run(
            idempotency_ledger_repository.mark_completed(
                record.conversation_id, record.message_id, access_context
            )
        )
        retry = asyncio.run(
            idempotency_ledger_repository.mark_completed(
                record.conversation_id, record.message_id, access_context
            )
        )

        assert first.status is IdempotencyStatus.COMPLETED
        assert retry == first

    def test_reserve_after_completion_returns_completed_reservation(
        self, idempotency_ledger_repository, access_context, idempotency_record_factory
    ):
        record = idempotency_record_factory()
        asyncio.run(idempotency_ledger_repository.reserve(record, access_context))

        completed = asyncio.run(
            idempotency_ledger_repository.mark_completed(
                record.conversation_id, record.message_id, access_context
            )
        )
        retry = asyncio.run(idempotency_ledger_repository.reserve(record, access_context))

        assert completed.status is IdempotencyStatus.COMPLETED
        assert retry == completed

    def test_mark_completed_rejects_unknown_message(
        self, idempotency_ledger_repository, access_context, idempotency_record_factory
    ):
        record = idempotency_record_factory()

        with pytest.raises(RepositoryNotFoundError):
            asyncio.run(
                idempotency_ledger_repository.mark_completed(
                    record.conversation_id, record.message_id, access_context
                )
            )

    def test_concurrent_identical_reservations_return_one_logical_record(
        self, idempotency_ledger_repository, access_context, idempotency_record_factory
    ):
        record = idempotency_record_factory()

        async def reserve_twice():
            return await asyncio.gather(
                idempotency_ledger_repository.reserve(record, access_context),
                idempotency_ledger_repository.reserve(record, access_context),
            )

        first, second = asyncio.run(reserve_twice())

        assert first == second == record

    def test_concurrent_conflicting_reservations_allow_only_one_payload(
        self, idempotency_ledger_repository, access_context, idempotency_record_factory
    ):
        record = idempotency_record_factory()
        changed = replace(record, message_id="message-2", payload_hash="sha256:other")

        async def reserve_both():
            return await asyncio.gather(
                idempotency_ledger_repository.reserve(record, access_context),
                idempotency_ledger_repository.reserve(changed, access_context),
                return_exceptions=True,
            )

        results = asyncio.run(reserve_both())

        assert sum(not isinstance(item, Exception) for item in results) == 1
        assert sum(isinstance(item, RepositoryConflictError) for item in results) == 1
