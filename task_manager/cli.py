"""Command-line interface for the Python Task Manager."""

from __future__ import annotations

import argparse
import sys
from collections.abc import Sequence
from pathlib import Path

from task_manager import __version__
from task_manager.models import Priority, Task
from task_manager.service import TaskManagerError, TaskService
from task_manager.storage import DEFAULT_STORAGE_PATH, JSONTaskStorage, StorageError


def format_task_line(task: Task) -> str:
    """Format a single task for terminal display."""
    marker = "x" if task.completed else " "
    return f"[{marker}] #{task.id} ({task.priority.value}) {task.title}"


def build_parser() -> argparse.ArgumentParser:
    """Build and configure the top-level CLI argument parser."""
    parser = argparse.ArgumentParser(
        prog="task-manager",
        description="A simple command-line task manager.",
    )
    parser.add_argument(
        "--version",
        action="version",
        version=f"%(prog)s {__version__}",
    )
    parser.add_argument(
        "--file",
        type=Path,
        default=DEFAULT_STORAGE_PATH,
        help=f"Path to the JSON task storage file (default: {DEFAULT_STORAGE_PATH}).",
    )

    subparsers = parser.add_subparsers(dest="command", required=True)

    # add
    add_parser = subparsers.add_parser("add", help="Add a new task.")
    add_parser.add_argument("title", help="Short description of the task.")
    add_parser.add_argument(
        "-p",
        "--priority",
        choices=[p.value for p in Priority],
        default=Priority.MEDIUM.value,
        help="Task priority (default: medium).",
    )

    # list
    list_parser = subparsers.add_parser("list", help="List tasks.")
    list_parser.add_argument(
        "-s",
        "--status",
        choices=["all", "pending", "completed"],
        default="all",
        help="Filter tasks by status (default: all).",
    )
    list_parser.add_argument(
        "-p",
        "--priority",
        choices=[p.value for p in Priority],
        default=None,
        help="Filter tasks by priority.",
    )

    # complete
    complete_parser = subparsers.add_parser(
        "complete", help="Mark a task as completed."
    )
    complete_parser.add_argument(
        "task_id", type=int, help="ID of the task to complete."
    )

    # delete
    delete_parser = subparsers.add_parser("delete", help="Delete a task.")
    delete_parser.add_argument("task_id", type=int, help="ID of the task to delete.")

    return parser


def main(argv: Sequence[str] | None = None) -> int:
    """CLI entrypoint returning an OS exit code (0 on success, 1 on error)."""
    parser = build_parser()
    args = parser.parse_args(argv)

    storage = JSONTaskStorage(args.file)
    service = TaskService(storage)

    try:
        if args.command == "add":
            task = service.add_task(args.title, priority=args.priority)
            print(f"Added task #{task.id}: {task.title} [{task.priority.value}]")
            return 0

        if args.command == "list":
            tasks = service.list_tasks(status=args.status, priority=args.priority)
            if not tasks:
                print("No tasks found.")
                return 0
            for task in tasks:
                print(format_task_line(task))
            return 0

        if args.command == "complete":
            task = service.complete_task(args.task_id)
            print(f"Completed task #{task.id}: {task.title}")
            return 0

        if args.command == "delete":
            task = service.delete_task(args.task_id)
            print(f"Deleted task #{task.id}: {task.title}")
            return 0

    except (ValueError, TaskManagerError, StorageError) as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1

    return 0


if __name__ == "__main__":
    sys.exit(main())
