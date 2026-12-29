"""JSON file persistence layer for tasks."""

from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path

from task_manager.models import Task

DEFAULT_STORAGE_PATH = Path("tasks.json")


class StorageError(Exception):
    """Raised when the task storage file cannot be read or parsed."""


@dataclass
class TaskStoreData:
    """In-memory representation of the persisted JSON store."""

    next_id: int
    tasks: list[Task]


class JSONTaskStorage:
    """Persists tasks to a local JSON file."""

    def __init__(self, file_path: Path | str = DEFAULT_STORAGE_PATH) -> None:
        self.file_path = Path(file_path)

    def load(self) -> TaskStoreData:
        """Load tasks and next_id from disk.

        Returns an empty store if the file does not exist or is empty.

        Raises:
            StorageError: If the file contains invalid JSON or a malformed structure.
        """
        if not self.file_path.exists():
            return TaskStoreData(next_id=1, tasks=[])

        try:
            raw_text = self.file_path.read_text(encoding="utf-8")
        except OSError as exc:
            raise StorageError(
                f"Failed to read storage file {self.file_path}: {exc}"
            ) from exc

        if not raw_text.strip():
            return TaskStoreData(next_id=1, tasks=[])

        try:
            payload = json.loads(raw_text)
        except json.JSONDecodeError as exc:
            raise StorageError(
                f"Storage file {self.file_path} contains invalid JSON: {exc.msg}"
            ) from exc

        if not isinstance(payload, dict) or not isinstance(payload.get("tasks"), list):
            raise StorageError(
                f"Storage file {self.file_path} has an invalid format: "
                "expected an object with a 'tasks' list."
            )

        try:
            tasks = [Task.from_dict(item) for item in payload["tasks"]]
        except ValueError as exc:
            raise StorageError(
                f"Storage file {self.file_path} contains an invalid task: {exc}"
            ) from exc

        highest_id = max((task.id for task in tasks), default=0)
        raw_next_id = payload.get("next_id", highest_id + 1)
        if (
            not isinstance(raw_next_id, int)
            or isinstance(raw_next_id, bool)
            or raw_next_id <= highest_id
        ):
            raw_next_id = highest_id + 1

        return TaskStoreData(next_id=raw_next_id, tasks=tasks)

    def save(self, data: TaskStoreData) -> None:
        """Write tasks and next_id to disk as formatted UTF-8 JSON."""
        self.file_path.parent.mkdir(parents=True, exist_ok=True)
        payload = {
            "next_id": data.next_id,
            "tasks": [task.to_dict() for task in data.tasks],
        }
        serialized = json.dumps(payload, indent=2, ensure_ascii=False) + "\n"
        try:
            self.file_path.write_text(serialized, encoding="utf-8")
        except OSError as exc:
            raise StorageError(
                f"Failed to write storage file {self.file_path}: {exc}"
            ) from exc
