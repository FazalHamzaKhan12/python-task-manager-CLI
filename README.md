# Python Task Manager CLI

A beginner-friendly, professionally structured Python command-line task manager designed for practicing **GitHub Actions CI** (automated testing, linting, and formatting checks).

The application itself uses only the **Python standard library** (`argparse`, `dataclasses`, `json`, `pathlib`) and persists tasks to a local JSON file (`tasks.json` by default).

## Project Structure

```text
.
├── task_manager/
│   ├── __init__.py   # Package exports and version
│   ├── __main__.py   # Entrypoint for `python -m task_manager`
│   ├── models.py     # Task dataclass, Priority enum, and validation
│   ├── storage.py    # JSON persistence and error handling
│   ├── service.py    # Core business logic (add, list, complete, delete)
│   └── cli.py        # Command-line argument parsing and output formatting
├── tests/
│   ├── conftest.py   # Shared pytest fixtures (isolated temp storage)
│   ├── test_models.py
│   ├── test_storage.py
│   ├── test_service.py
│   └── test_cli.py
├── pyproject.toml    # Ruff linter/formatter and pytest configuration
├── requirements.txt  # Development and test dependencies
└── README.md
```

## Requirements

- Python 3.10+

## Installation

1. Create and activate a virtual environment:

   **Windows (PowerShell):**
   ```powershell
   python -m venv .venv
   .\.venv\Scripts\Activate.ps1
   ```

   **macOS / Linux:**
   ```bash
   python3 -m venv .venv
   source .venv/bin/activate
   ```

2. Install development dependencies:

   ```bash
   pip install -r requirements.txt
   ```

## Usage

Run the CLI as a Python module:

```bash
# Add tasks (default priority is "medium")
python -m task_manager add "Set up GitHub Actions CI" --priority high
python -m task_manager add "Write README documentation" -p low

# List all tasks
python -m task_manager list

# Filter tasks by status or priority
python -m task_manager list --status pending
python -m task_manager list --status completed
python -m task_manager list --priority high

# Complete a task by ID
python -m task_manager complete 1

# Delete a task by ID
python -m task_manager delete 2

# Use a custom JSON file instead of tasks.json
python -m task_manager --file my_tasks.json list
```

## Running Tests & Linting Locally

Run the full test suite with `pytest`:

```bash
pytest
```

Run Ruff linting and formatting checks:

```bash
ruff check .
ruff format --check .
```

Auto-fix lint issues or format code with Ruff:

```bash
ruff check --fix .
ruff format .
```

## Built-in Edge Cases Covered by Tests

This project includes several realistic edge cases to make your test suite meaningful in CI:

- **Blank or whitespace-only titles** are rejected; valid titles are trimmed.
- **Overly long titles** (> 200 characters) are rejected.
- **Duplicate active tasks** (case-insensitive) are rejected, while re-adding a title after completing the original task is allowed.
- **Monotonic IDs**: deleting the latest task never reuses its ID for subsequent tasks.
- **Invalid or missing task IDs** (including `0` and negative numbers) raise `TaskNotFoundError`.
- **Completing an already completed task** raises `TaskAlreadyCompletedError`.
- **Storage resilience**: missing or empty JSON files initialize cleanly, Unicode/emoji titles are preserved, and corrupted or malformed JSON raises `StorageError`.
