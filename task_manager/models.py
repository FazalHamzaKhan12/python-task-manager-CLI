"""Data models and validation helpers for the Task Manager."""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime, timezone
from enum import Enum
from typing import Any

MAX_TITLE_LENGTH = 200


class Priority(str, Enum):
    """Supported priority levels for a task."""

    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"

    @classmethod
    def from_str(cls, value: str) -> Priority:
        """Parse a priority string case-insensitively."""
        normalized = value.strip().lower()
        try:
            return cls(normalized)
        except ValueError as exc:
            valid = ", ".join(p.value for p in cls)
            raise ValueError(
                f"Invalid priority {value!r}. Choose from: {valid}."
            ) from exc


def validate_title(title: str) -> str:
    """Validate and normalize a task title.

    Raises:
        ValueError: If the title is empty, whitespace-only, or exceeds MAX_TITLE_LENGTH.
    """
    if not isinstance(title, str):
        raise ValueError("Task title must be a string.")

    cleaned = title.strip()
    if not cleaned:
        raise ValueError("Task title cannot be empty or whitespace.")

    if len(cleaned) > MAX_TITLE_LENGTH:
        raise ValueError(
            f"Task title cannot exceed {MAX_TITLE_LENGTH} characters "
            f"(got {len(cleaned)})."
        )

    return cleaned


def utc_now_iso() -> str:
    """Return the current UTC timestamp in ISO-8601 format."""
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


@dataclass
class Task:
    """Represents a single task item."""

    id: int
    title: str
    priority: Priority = Priority.MEDIUM
    completed: bool = False
    created_at: str = field(default_factory=utc_now_iso)
    completed_at: str | None = None

    def __post_init__(self) -> None:
        if not isinstance(self.id, int) or isinstance(self.id, bool) or self.id < 1:
            raise ValueError(f"Task id must be a positive integer, got {self.id!r}.")
        self.title = validate_title(self.title)
        if not isinstance(self.priority, Priority):
            self.priority = Priority.from_str(str(self.priority))

    def to_dict(self) -> dict[str, Any]:
        """Serialize the task to a JSON-compatible dictionary."""
        return {
            "id": self.id,
            "title": self.title,
            "priority": self.priority.value,
            "completed": self.completed,
            "created_at": self.created_at,
            "completed_at": self.completed_at,
        }

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> Task:
        """Deserialize a task from a dictionary."""
        if not isinstance(data, dict):
            raise ValueError("Task record must be a JSON object.")

        required_keys = {"id", "title"}
        missing = required_keys - data.keys()
        if missing:
            missing_list = ", ".join(sorted(missing))
            raise ValueError(
                f"Task record is missing required field(s): {missing_list}."
            )

        return cls(
            id=data["id"],
            title=data["title"],
            priority=Priority.from_str(
                str(data.get("priority", Priority.MEDIUM.value))
            ),
            completed=bool(data.get("completed", False)),
            created_at=str(data.get("created_at") or utc_now_iso()),
            completed_at=data.get("completed_at"),
        )
