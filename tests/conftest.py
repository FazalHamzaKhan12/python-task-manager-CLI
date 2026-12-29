"""Shared pytest fixtures for the task manager test suite."""

from pathlib import Path

import pytest

from task_manager.service import TaskService
from task_manager.storage import JSONTaskStorage


@pytest.fixture
def storage_path(tmp_path: Path) -> Path:
    """Return a temporary JSON file path isolated per test."""
    return tmp_path / "tasks.json"


@pytest.fixture
def storage(storage_path: Path) -> JSONTaskStorage:
    """Return a JSONTaskStorage backed by a temporary file."""
    return JSONTaskStorage(storage_path)


@pytest.fixture
def service(storage: JSONTaskStorage) -> TaskService:
    """Return a TaskService using the temporary storage."""
    return TaskService(storage)
