"""JSON serialization for SQL Server State payload columns."""

import json
from dataclasses import asdict, is_dataclass
from datetime import datetime
from enum import Enum
from typing import Any

from data_contracts.models import (
    ApprovalDecision,
    ApprovalRecord,
    ApprovalStatus,
    ClarificationRecord,
    ClarificationResolution,
    ClarificationStatus,
    ConversationStateRecord,
    ConversationStateStatus,
    TaskStateRecord,
    TaskStatus,
)


def _json_default(value: Any) -> Any:
    if isinstance(value, Enum):
        return value.value
    if isinstance(value, datetime):
        return value.isoformat()
    if is_dataclass(value):
        return asdict(value)
    raise TypeError(f"Unsupported JSON value: {type(value).__name__}")


def to_payload(record: Any) -> str:
    return json.dumps(asdict(record), default=_json_default, ensure_ascii=False)


def _datetime(value: Any) -> Any:
    return datetime.fromisoformat(value) if value is not None else None


def conversation_state_from_payload(payload: str) -> ConversationStateRecord:
    data = json.loads(payload)
    data["status"] = ConversationStateStatus(data["status"])
    data["updated_at"] = _datetime(data["updated_at"])
    data["expires_at"] = _datetime(data.get("expires_at"))
    data["missing_slots"] = tuple(data.get("missing_slots", ()))
    return ConversationStateRecord(**data)


def task_state_from_payload(payload: str) -> TaskStateRecord:
    data = json.loads(payload)
    data["status"] = TaskStatus(data["status"])
    data["created_at"] = _datetime(data["created_at"])
    data["updated_at"] = _datetime(data["updated_at"])
    data["expires_at"] = _datetime(data.get("expires_at"))
    data["action_states"] = tuple(data.get("action_states", ()))
    data["result_references"] = tuple(data.get("result_references", ()))
    return TaskStateRecord(**data)


def clarification_from_payload(payload: str) -> ClarificationRecord:
    data = json.loads(payload)
    data["status"] = ClarificationStatus(data["status"])
    data["created_at"] = _datetime(data["created_at"])
    data["expires_at"] = _datetime(data.get("expires_at"))
    resolution = data.get("resolution")
    if resolution is not None:
        resolution["resolved_at"] = _datetime(resolution["resolved_at"])
        data["resolution"] = ClarificationResolution(**resolution)
    return ClarificationRecord(**data)


def approval_from_payload(payload: str) -> ApprovalRecord:
    data = json.loads(payload)
    data["status"] = ApprovalStatus(data["status"])
    data["decision"] = (
        ApprovalDecision(data["decision"]) if data.get("decision") else None
    )
    data["created_at"] = _datetime(data["created_at"])
    data["expires_at"] = _datetime(data["expires_at"])
    data["decided_at"] = _datetime(data.get("decided_at"))
    data["action_ids"] = tuple(data.get("action_ids", ()))
    return ApprovalRecord(**data)
