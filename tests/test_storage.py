"""Unit tests for task_manager.storage."""

from pathlib import Path

import pytest

from task_manager.models import Priority, Task
from task_manager.storage import JSONTaskStorage, StorageError, TaskStoreData


class TestJSONTaskStorage:
    def test_load_returns_empty_store_when_file_missing(
        self, storage: JSONTaskStorage
    ) -> None:
        data = storage.load()
        assert data.next_id == 1
        assert data.tasks == []

    def test_load_returns_empty_store_when_file_is_empty(
        self, storage_path: Path, storage: JSONTaskStorage
    ) -> None:
        storage_path.write_text("   \n\t  ", encoding="utf-8")
        data = storage.load()
        assert data.next_id == 1
        assert data.tasks == []

    def test_save_and_load_preserves_unicode_titles(
        self, storage: JSONTaskStorage
    ) -> None:
        task = Task(id=1, title="Café review ☕ — résumé", priority=Priority.LOW)
        storage.save(TaskStoreData(next_id=2, tasks=[task]))

        loaded = storage.load()
        assert loaded.next_id == 2
        assert len(loaded.tasks) == 1
        assert loaded.tasks[0].title == "Café review ☕ — résumé"

    def test_load_raises_storage_error_on_corrupted_json(
        self, storage_path: Path, storage: JSONTaskStorage
    ) -> None:
        storage_path.write_text("{not valid json", encoding="utf-8")
        with pytest.raises(StorageError, match="invalid JSON"):
            storage.load()

    def test_load_raises_storage_error_on_wrong_top_level_structure(
        self, storage_path: Path, storage: JSONTaskStorage
    ) -> None:
        storage_path.write_text('["not", "an", "object"]', encoding="utf-8")
        with pytest.raises(StorageError, match="invalid format"):
            storage.load()

    def test_load_raises_storage_error_on_invalid_task_record(
        self, storage_path: Path, storage: JSONTaskStorage
    ) -> None:
        storage_path.write_text(
            '{"next_id": 2, "tasks": [{"id": -5, "title": "Broken"}]}',
            encoding="utf-8",
        )
        with pytest.raises(StorageError, match="invalid task"):
            storage.load()

    def test_load_repairs_stale_next_id(
        self, storage_path: Path, storage: JSONTaskStorage
    ) -> None:
        storage_path.write_text(
            '{"next_id": 1, "tasks": [{"id": 5, "title": "Existing"}]}',
            encoding="utf-8",
        )
        loaded = storage.load()
        assert loaded.next_id == 6
