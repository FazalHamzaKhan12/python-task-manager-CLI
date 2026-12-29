"""Python Task Manager CLI package."""

__version__ = "1.0.0"

from task_manager.models import Priority, Task
from task_manager.service import (
    DuplicateTaskError,
    TaskAlreadyCompletedError,
    TaskManagerError,
    TaskNotFoundError,
    TaskService,
)
from task_manager.storage import JSONTaskStorage, StorageError

__all__ = [
    "DuplicateTaskError",
    "JSONTaskStorage",
    "Priority",
    "StorageError",
    "Task",
    "TaskAlreadyCompletedError",
    "TaskManagerError",
    "TaskNotFoundError",
    "TaskService",
    "__version__",
]
