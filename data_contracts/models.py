"""Storage-independent models for the AI Assistant data foundation."""

from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import Any, Mapping, Optional


@dataclass(frozen=True)
class AccessContext:
    """Trusted ownership context created by the application authentication layer."""

    company_id: str
    user_id: str


class HistorySearchMode(str, Enum):
    LEXICAL = "lexical"
    SEMANTIC = "semantic"
    HYBRID = "hybrid"


@dataclass(frozen=True)
class MessageSearchResult:
    """A ranked history hit; score semantics are defined by the search adapter."""

    message: "MessageRecord"
    score: float
    matched_text: Optional[str] = None


class ConversationStatus(str, Enum):
    ACTIVE = "active"
    ARCHIVED = "archived"
    DELETED = "deleted"


class MessageRole(str, Enum):
    USER = "user"
    ASSISTANT = "assistant"
    TOOL = "tool"


class MemoryStatus(str, Enum):
    ACTIVE = "active"
    SUPERSEDED = "superseded"
    DELETED = "deleted"


class ConversationStateStatus(str, Enum):
    IDLE = "idle"
    PROCESSING = "processing"
    WAITING_CLARIFICATION = "waiting_clarification"
    WAITING_APPROVAL = "waiting_approval"
    FAILED = "failed"


class TaskStatus(str, Enum):
    CREATED = "created"
    PLANNING = "planning"
    WAITING_CLARIFICATION = "waiting_clarification"
    WAITING_APPROVAL = "waiting_approval"
    RUNNING = "running"
    PARTIALLY_COMPLETED = "partially_completed"
    COMPLETED = "completed"
    FAILED = "failed"
    CANCELLED = "cancelled"


class ClarificationStatus(str, Enum):
    PENDING = "pending"
    RESOLVED = "resolved"
    CANCELLED = "cancelled"
    EXPIRED = "expired"


class ApprovalStatus(str, Enum):
    PENDING = "pending"
    APPROVED = "approved"
    REJECTED = "rejected"
    CANCELLED = "cancelled"
    EXPIRED = "expired"


class ApprovalDecision(str, Enum):
    APPROVE = "approve"
    REJECT = "reject"


class IdempotencyStatus(str, Enum):
    PENDING = "pending"
    COMPLETED = "completed"


@dataclass(frozen=True)
class IdempotencyRecord:
    """Metadata reservation for one immutable message append request."""

    company_id: str
    user_id: str
    conversation_id: str
    message_id: str
    idempotency_key: str
    payload_hash: str
    status: IdempotencyStatus
    created_at: datetime
    updated_at: datetime


@dataclass(frozen=True)
class ClarificationResolution:
    values: Mapping[str, Any]
    answered_by_message_id: str
    resolved_at: datetime


@dataclass(frozen=True)
class ConversationRecord:
    conversation_id: str
    company_id: str
    user_id: str
    status: ConversationStatus
    created_at: datetime
    updated_at: datetime
    title: Optional[str] = None
    last_message_at: Optional[datetime] = None
    schema_version: str = "1"
    version: int = 1


@dataclass(frozen=True)
class MessageRecord:
    message_id: str
    conversation_id: str
    turn_id: str
    company_id: str
    user_id: str
    sequence_no: int
    role: MessageRole
    content: str
    created_at: datetime
    correlation_id: str
    content_type: str = "text"
    status: str = "complete"
    metadata: Mapping[str, Any] = field(default_factory=dict)
    schema_version: str = "1"


@dataclass(frozen=True)
class MemoryRecord:
    memory_id: str
    company_id: str
    user_id: str
    memory_type: str
    fact: str
    normalized_key: str
    source_message_ids: tuple[str, ...]
    confidence: float
    status: MemoryStatus
    created_at: datetime
    updated_at: datetime
    sensitivity: str = "normal"
    valid_from: Optional[datetime] = None
    valid_until: Optional[datetime] = None
    last_confirmed_at: Optional[datetime] = None
    schema_version: str = "1"


@dataclass(frozen=True)
class ConversationStateRecord:
    conversation_id: str
    company_id: str
    user_id: str
    domain_id: str
    status: ConversationStateStatus
    phase: str
    version: int
    updated_at: datetime
    active_turn_id: Optional[str] = None
    intent: Optional[str] = None
    slots: Mapping[str, Any] = field(default_factory=dict)
    missing_slots: tuple[str, ...] = ()
    pending_plan: Optional[Mapping[str, Any]] = None
    pending_clarification_id: Optional[str] = None
    pending_approval_id: Optional[str] = None
    last_message_id: Optional[str] = None
    next_sequence_no: int = 1
    expires_at: Optional[datetime] = None


@dataclass(frozen=True)
class TaskStateRecord:
    task_id: str
    conversation_id: str
    turn_id: str
    company_id: str
    user_id: str
    status: TaskStatus
    version: int
    created_at: datetime
    updated_at: datetime
    plan_id: Optional[str] = None
    plan_version: Optional[str] = None
    current_action_id: Optional[str] = None
    action_states: tuple[Mapping[str, Any], ...] = ()
    result_references: tuple[str, ...] = ()
    expires_at: Optional[datetime] = None


@dataclass(frozen=True)
class ClarificationRecord:
    clarification_id: str
    conversation_id: str
    turn_id: str
    company_id: str
    user_id: str
    question: str
    slot: str
    status: ClarificationStatus
    version: int
    created_at: datetime
    expires_at: Optional[datetime] = None
    resolution: Optional[ClarificationResolution] = None


@dataclass(frozen=True)
class ApprovalRecord:
    approval_id: str
    conversation_id: str
    task_id: str
    company_id: str
    user_id: str
    plan_id: str
    plan_hash: str
    status: ApprovalStatus
    version: int
    created_at: datetime
    expires_at: datetime
    action_ids: tuple[str, ...] = ()
    summary: str = ""
    decision: Optional[ApprovalDecision] = None
    decided_at: Optional[datetime] = None
    decided_by_user_id: Optional[str] = None
