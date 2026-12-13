"""Repository protocols for the data foundation.

Implementations own persistence details and must enforce the supplied access
context on every read, search, update, and delete operation.
"""

from typing import Optional, Protocol, Sequence

from data_contracts.models import (
    AccessContext, ApprovalRecord, ClarificationRecord, ConversationRecord,
    ConversationStateRecord, MemoryRecord, MessageRecord, TaskStateRecord,
)


class ConversationHistoryRepository(Protocol):
    async def create_conversation(self, conversation: ConversationRecord, access_context: AccessContext) -> None: ...

    async def get_conversation(self, conversation_id: str, access_context: AccessContext) -> Optional[ConversationRecord]: ...

    async def append_message(
        self, message: MessageRecord, access_context: AccessContext, idempotency_key: str
    ) -> None: ...

    async def get_messages(
        self, conversation_id: str, access_context: AccessContext, limit: int,
        before_sequence_no: Optional[int] = None,
    ) -> Sequence[MessageRecord]: ...


class UserMemoryRepository(Protocol):
    async def list_user_memory(self, access_context: AccessContext, limit: int) -> Sequence[MemoryRecord]: ...

    async def upsert_user_memory(
        self, memory: MemoryRecord, access_context: AccessContext, idempotency_key: str
    ) -> None: ...

    async def delete_user_memory(self, memory_id: str, access_context: AccessContext) -> bool: ...


class ConversationStateRepository(Protocol):
    async def get_state(
        self, conversation_id: str, access_context: AccessContext
    ) -> Optional[ConversationStateRecord]: ...

    async def create_state(self, state: ConversationStateRecord, access_context: AccessContext) -> None: ...

    async def update_state(
        self, state: ConversationStateRecord, access_context: AccessContext, expected_version: int
    ) -> ConversationStateRecord: ...


class TaskStateRepository(Protocol):
    async def create_task(self, task: TaskStateRecord, access_context: AccessContext) -> None: ...

    async def get_task(self, task_id: str, access_context: AccessContext) -> Optional[TaskStateRecord]: ...

    async def update_task(
        self, task: TaskStateRecord, access_context: AccessContext, expected_version: int
    ) -> TaskStateRecord: ...


class ClarificationRepository(Protocol):
    async def create_clarification(
        self, clarification: ClarificationRecord, access_context: AccessContext
    ) -> None: ...

    async def get_pending_clarification(
        self, conversation_id: str, access_context: AccessContext
    ) -> Optional[ClarificationRecord]: ...

    async def resolve_clarification(
        self, clarification_id: str, resolution: dict, access_context: AccessContext,
        expected_version: int,
    ) -> ClarificationRecord: ...


class ApprovalRepository(Protocol):
    async def create_approval(self, approval: ApprovalRecord, access_context: AccessContext) -> None: ...

    async def get_approval(
        self, approval_id: str, access_context: AccessContext
    ) -> Optional[ApprovalRecord]: ...

    async def resolve_approval(
        self, approval_id: str, decision: str, access_context: AccessContext,
        expected_version: int,
    ) -> ApprovalRecord: ...
