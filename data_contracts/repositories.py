"""Storage-independent repository protocols.

All methods are scoped by a trusted AccessContext. Implementations must enforce
company_id and user_id in the persistence query, not after loading the record.

Idempotency contract:
- A key is scoped to the owning company, user, and conversation.
- Repeating the same key with the same immutable payload returns the original record.
- Reusing a key with a different payload raises RepositoryConflictError.
- Reusing a message ID with a different key raises RepositoryConflictError.
"""

from datetime import datetime
from typing import Optional, Protocol, Sequence

from data_contracts.models import (
    AccessContext,
    ApprovalDecision,
    ApprovalRecord,
    ClarificationRecord,
    ClarificationResolution,
    ConversationRecord,
    ConversationStateRecord,
    HistorySearchMode,
    IdempotencyRecord,
    MemoryRecord,
    MessageRecord,
    MessageSearchResult,
    TaskStateRecord,
)


class ConversationHistoryRepository(Protocol):
    async def create_conversation(
        self, conversation: ConversationRecord, access_context: AccessContext
    ) -> None: ...

    async def get_conversation(
        self, conversation_id: str, access_context: AccessContext
    ) -> Optional[ConversationRecord]: ...

    async def list_conversations(
        self, access_context: AccessContext, limit: int,
        before_created_at: Optional[datetime] = None,
    ) -> Sequence[ConversationRecord]: ...

    async def update_conversation(
        self, conversation: ConversationRecord, access_context: AccessContext,
        expected_version: int,
    ) -> ConversationRecord:
        """Compare-and-swap metadata update; deleted conversations remain soft-deleted."""
        ...

    async def delete_conversation(
        self, conversation_id: str, access_context: AccessContext,
        expected_version: int,
    ) -> bool:
        """Soft-delete only the caller-owned conversation."""
        ...

    async def append_message(
        self, message: MessageRecord, access_context: AccessContext, idempotency_key: str
    ) -> MessageRecord:
        """Append once; an identical retry returns the originally persisted message."""
        ...

    async def get_messages(
        self, conversation_id: str, access_context: AccessContext, limit: int,
        before_sequence_no: Optional[int] = None,
    ) -> Sequence[MessageRecord]: ...

    async def search_messages(
        self,
        query: str,
        access_context: AccessContext,
        limit: int,
        mode: HistorySearchMode = HistorySearchMode.HYBRID,
        conversation_id: Optional[str] = None,
    ) -> Sequence[MessageSearchResult]:
        """Search only caller-visible history; ownership filters apply before ranking."""
        ...


class IdempotencyLedgerRepository(Protocol):
    async def reserve(
        self, record: IdempotencyRecord, access_context: AccessContext
    ) -> IdempotencyRecord:
        """Atomically create a PENDING reservation or return an identical one.

        New reservations must have non-empty identifiers/hash and PENDING status.
        Uniqueness is enforced for both (owner, conversation, message_id) and
        (owner, conversation, idempotency_key). A mismatch raises conflict.
        """
        ...

    async def mark_completed(
        self,
        conversation_id: str,
        message_id: str,
        access_context: AccessContext,
    ) -> IdempotencyRecord:
        """Mark a reservation completed; repeated completion is idempotent."""
        ...


class UserMemoryRepository(Protocol):
    async def search_user_memory(
        self, query: str, access_context: AccessContext, limit: int
    ) -> Sequence[MemoryRecord]: ...

    async def list_user_memory(
        self, access_context: AccessContext, limit: int
    ) -> Sequence[MemoryRecord]: ...

    async def upsert_user_memory(
        self, memory: MemoryRecord, access_context: AccessContext, idempotency_key: str
    ) -> MemoryRecord:
        """An identical retry returns the persisted record; key/payload mismatch conflicts."""
        ...

    async def delete_user_memory(
        self, memory_id: str, access_context: AccessContext
    ) -> bool: ...


class ConversationStateRepository(Protocol):
    async def get_state(
        self, conversation_id: str, access_context: AccessContext
    ) -> Optional[ConversationStateRecord]: ...

    async def create_state(
        self, state: ConversationStateRecord, access_context: AccessContext
    ) -> None:
        """Create version 1 state; duplicate keys raise RepositoryConflictError."""
        ...

    async def update_state(
        self,
        state: ConversationStateRecord,
        access_context: AccessContext,
        expected_version: int,
    ) -> ConversationStateRecord:
        """Compare-and-swap; persist version=expected_version+1 or raise conflict."""
        ...


class TaskStateRepository(Protocol):
    async def create_task(
        self, task: TaskStateRecord, access_context: AccessContext
    ) -> None: ...

    async def get_task(
        self, task_id: str, access_context: AccessContext
    ) -> Optional[TaskStateRecord]: ...

    async def update_task(
        self,
        task: TaskStateRecord,
        access_context: AccessContext,
        expected_version: int,
    ) -> TaskStateRecord:
        """Compare-and-swap; persist version=expected_version+1 or raise conflict."""
        ...


class ClarificationRepository(Protocol):
    async def create_clarification(
        self, clarification: ClarificationRecord, access_context: AccessContext
    ) -> None:
        """Only one pending clarification may exist per conversation."""
        ...

    async def get_clarification(
        self, clarification_id: str, access_context: AccessContext
    ) -> Optional[ClarificationRecord]: ...

    async def get_pending_clarification(
        self, conversation_id: str, access_context: AccessContext
    ) -> Optional[ClarificationRecord]: ...

    async def resolve_clarification(
        self,
        clarification_id: str,
        resolution: ClarificationResolution,
        access_context: AccessContext,
        expected_version: int,
    ) -> ClarificationRecord:
        """Resolve only a pending record using compare-and-swap."""
        ...


class ApprovalRepository(Protocol):
    async def create_approval(
        self, approval: ApprovalRecord, access_context: AccessContext
    ) -> None: ...

    async def get_approval(
        self, approval_id: str, access_context: AccessContext
    ) -> Optional[ApprovalRecord]: ...

    async def resolve_approval(
        self,
        approval_id: str,
        decision: ApprovalDecision,
        access_context: AccessContext,
        expected_version: int,
    ) -> ApprovalRecord:
        """Resolve only the exact pending approval/plan snapshot using compare-and-swap."""
        ...
