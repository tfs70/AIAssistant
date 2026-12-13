"""Storage-independent repository protocols.

All methods are scoped by a trusted AccessContext. Implementations must enforce
company_id and user_id in the persistence query, not after loading the record.
"""

from typing import Optional, Protocol, Sequence

from data_contracts.models import (
    AccessContext,
    ApprovalDecision,
    ApprovalRecord,
    ClarificationRecord,
    ClarificationResolution,
    ConversationStateRecord,
    TaskStateRecord,
)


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
