"""Core business logic for managing tasks."""

from __future__ import annotations

from task_manager.models import Priority, Task, utc_now_iso, validate_title
from task_manager.storage import JSONTaskStorage


class TaskManagerError(Exception):
    """Base exception for task management domain errors."""


class TaskNotFoundError(TaskManagerError):
    """Raised when no task matches the requested ID."""


class DuplicateTaskError(TaskManagerError):
    """Raised when adding an active task whose title already exists."""


class TaskAlreadyCompletedError(TaskManagerError):
    """Raised when attempting to complete a task that is already done."""


class TaskService:
    """High-level operations for adding, listing, completing, and deleting tasks."""

    def __init__(self, storage: JSONTaskStorage) -> None:
        self.storage = storage

    def add_task(self, title: str, priority: Priority | str = Priority.MEDIUM) -> Task:
        """Create and persist a new task.

        Raises:
            ValueError: If the title or priority is invalid.
            DuplicateTaskError: If an incomplete task with the same title already exists
                (case-insensitive).
        """
        cleaned_title = validate_title(title)
        parsed_priority = (
            priority if isinstance(priority, Priority) else Priority.from_str(priority)
        )

        store = self.storage.load()
        normalized_new = cleaned_title.casefold()
        for existing in store.tasks:
            if not existing.completed and existing.title.casefold() == normalized_new:
                raise DuplicateTaskError(
                    f"An active task with title {cleaned_title!r} already exists "
                    f"(ID #{existing.id})."
                )

        task = Task(id=store.next_id, title=cleaned_title, priority=parsed_priority)
        store.tasks.append(task)
        store.next_id += 1
        self.storage.save(store)
        return task

    def list_tasks(
        self,
        *,
        status: str = "all",
        priority: Priority | str | None = None,
    ) -> list[Task]:
        """Return tasks optionally filtered by completion status and/or priority.

        Args:
            status: One of ``"all"``, ``"pending"``, or ``"completed"``.
            priority: Optional priority filter (``"low"``, ``"medium"``, ``"high"``).
        """
        valid_statuses = {"all", "pending", "completed"}
        normalized_status = status.strip().lower()
        if normalized_status not in valid_statuses:
            choices = ", ".join(sorted(valid_statuses))
            raise ValueError(f"Invalid status {status!r}. Choose from: {choices}.")

        parsed_priority: Priority | None = None
        if priority is not None:
            parsed_priority = (
                priority
                if isinstance(priority, Priority)
                else Priority.from_str(priority)
            )

        store = self.storage.load()
        tasks = store.tasks

        if normalized_status == "pending":
            tasks = [t for t in tasks if not t.completed]
        elif normalized_status == "completed":
            tasks = [t for t in tasks if t.completed]

        if parsed_priority is not None:
            tasks = [t for t in tasks if t.priority == parsed_priority]

        return tasks

    def complete_task(self, task_id: int) -> Task:
        """Mark a task as completed.

        Raises:
            TaskNotFoundError: If no task with ``task_id`` exists.
            TaskAlreadyCompletedError: If the task is already completed.
        """
        if task_id < 1:
            raise TaskNotFoundError(f"Task #{task_id} not found.")

        store = self.storage.load()
        for task in store.tasks:
            if task.id == task_id:
                if task.completed:
                    raise TaskAlreadyCompletedError(
                        f"Task #{task_id} is already completed."
                    )
                task.completed = True
                task.completed_at = utc_now_iso()
                self.storage.save(store)
                return task

        raise TaskNotFoundError(f"Task #{task_id} not found.")

    def delete_task(self, task_id: int) -> Task:
        """Delete a task by its ID and return the removed task.

        Raises:
            TaskNotFoundError: If no task with ``task_id`` exists.
        """
        if task_id < 1:
            raise TaskNotFoundError(f"Task #{task_id} not found.")

        store = self.storage.load()
        for index, task in enumerate(store.tasks):
            if task.id == task_id:
                removed = store.tasks.pop(index)
                self.storage.save(store)
                return removed

        raise TaskNotFoundError(f"Task #{task_id} not found.")
