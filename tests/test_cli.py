"""End-to-end CLI tests for task_manager.cli."""

from pathlib import Path

import pytest

from task_manager.cli import main


class TestCLI:
    def test_full_task_lifecycle(
        self, storage_path: Path, capsys: pytest.CaptureFixture[str]
    ) -> None:
        file_flag = ["--file", str(storage_path)]

        # Add a task
        assert main([*file_flag, "add", "Learn GitHub Actions", "-p", "high"]) == 0
        out = capsys.readouterr().out
        assert "Added task #1: Learn GitHub Actions [high]" in out

        # List tasks
        assert main([*file_flag, "list"]) == 0
        out = capsys.readouterr().out
        assert "[ ] #1 (high) Learn GitHub Actions" in out

        # Complete task
        assert main([*file_flag, "complete", "1"]) == 0
        out = capsys.readouterr().out
        assert "Completed task #1: Learn GitHub Actions" in out

        # List completed tasks
        assert main([*file_flag, "list", "--status", "completed"]) == 0
        out = capsys.readouterr().out
        assert "[x] #1 (high) Learn GitHub Actions" in out

        # Delete task
        assert main([*file_flag, "delete", "1"]) == 0
        out = capsys.readouterr().out
        assert "Deleted task #1: Learn GitHub Actions" in out

        # List when empty
        assert main([*file_flag, "list"]) == 0
        out = capsys.readouterr().out
        assert "No tasks found." in out

    def test_cli_returns_nonzero_and_writes_stderr_on_blank_title(
        self, storage_path: Path, capsys: pytest.CaptureFixture[str]
    ) -> None:
        exit_code = main(["--file", str(storage_path), "add", "   "])
        captured = capsys.readouterr()

        assert exit_code == 1
        assert "Error:" in captured.err
        assert "cannot be empty" in captured.err

    def test_cli_returns_nonzero_when_deleting_missing_task(
        self, storage_path: Path, capsys: pytest.CaptureFixture[str]
    ) -> None:
        exit_code = main(["--file", str(storage_path), "delete", "99"])
        captured = capsys.readouterr()

        assert exit_code == 1
        assert "Task #99 not found" in captured.err

    def test_cli_handles_corrupted_storage_file(
        self, storage_path: Path, capsys: pytest.CaptureFixture[str]
    ) -> None:
        storage_path.write_text("{corrupt", encoding="utf-8")
        exit_code = main(["--file", str(storage_path), "list"])
        captured = capsys.readouterr()

        assert exit_code == 1
        assert "invalid JSON" in captured.err
