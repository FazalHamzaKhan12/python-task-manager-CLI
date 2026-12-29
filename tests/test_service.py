"""Unit tests for task_manager.service including intentional edge cases."""

import pytest

from task_manager.models import Priority
from task_manager.service import (
    DuplicateTaskError,
    TaskAlreadyCompletedError,
    TaskNotFoundError,
    TaskService,
)


class TestAddTask:
    def test_add_task_assigns_incremental_ids(self, service: TaskService) -> None:
        first = service.add_task("Set up repository")
        second = service.add_task("Write unit tests", priority="high")

        assert first.id == 1
        assert first.priority is Priority.MEDIUM
        assert second.id == 2
        assert second.priority is Priority.HIGH

    def test_add_task_rejects_duplicate_active_title_case_insensitive(
        self, service: TaskService
    ) -> None:
        service.add_task("Buy milk")
        with pytest.raises(DuplicateTaskError, match="already exists"):
            service.add_task("  BUY MILK  ")

    def test_add_task_allows_same_title_after_original_is_completed(
        self, service: TaskService
    ) -> None:
        first = service.add_task("Buy milk")
        service.complete_task(first.id)

        second = service.add_task("Buy milk")
        assert second.id == 2
        assert second.completed is False

    def test_id_is_never_reused_after_deleting_latest_task(
        self, service: TaskService
    ) -> None:
        t1 = service.add_task("First")
        t2 = service.add_task("Second")
        service.delete_task(t2.id)

        t3 = service.add_task("Third")
        assert t1.id == 1
        assert t3.id == 3


class TestListTasks:
    def test_list_tasks_filters_by_status_and_priority(
        self, service: TaskService
    ) -> None:
        t1 = service.add_task("Low pending", priority="low")
        t2 = service.add_task("High completed", priority="high")
        t3 = service.add_task("High pending", priority="high")
        service.complete_task(t2.id)

        assert [t.id for t in service.list_tasks()] == [t1.id, t2.id, t3.id]
        assert [t.id for t in service.list_tasks(status="pending")] == [t1.id, t3.id]
        assert [t.id for t in service.list_tasks(status="completed")] == [t2.id]
        assert [
            t.id for t in service.list_tasks(status="pending", priority="high")
        ] == [t3.id]

    def test_list_tasks_rejects_invalid_status(self, service: TaskService) -> None:
        with pytest.raises(ValueError, match="Invalid status"):
            service.list_tasks(status="archived")


class TestCompleteTask:
    def test_complete_task_sets_completed_flag_and_timestamp(
        self, service: TaskService
    ) -> None:
        task = service.add_task("Run pytest")
        completed = service.complete_task(task.id)

        assert completed.completed is True
        assert completed.completed_at is not None

    def test_complete_task_raises_when_already_completed(
        self, service: TaskService
    ) -> None:
        task = service.add_task("Run Ruff")
        service.complete_task(task.id)

        with pytest.raises(TaskAlreadyCompletedError, match="already completed"):
            service.complete_task(task.id)

    @pytest.mark.parametrize("missing_id", [-1, 0, 999])
    def test_complete_task_raises_when_not_found(
        self, service: TaskService, missing_id: int
    ) -> None:
        with pytest.raises(TaskNotFoundError, match="not found"):
            service.complete_task(missing_id)


class TestDeleteTask:
    def test_delete_task_removes_only_target_task(self, service: TaskService) -> None:
        t1 = service.add_task("Keep me")
        t2 = service.add_task("Delete me")

        removed = service.delete_task(t2.id)
        remaining = service.list_tasks()

        assert removed.id == t2.id
        assert [t.id for t in remaining] == [t1.id]

    @pytest.mark.parametrize("missing_id", [-5, 0, 42])
    def test_delete_task_raises_when_not_found(
        self, service: TaskService, missing_id: int
    ) -> None:
        with pytest.raises(TaskNotFoundError, match="not found"):
            service.delete_task(missing_id)
