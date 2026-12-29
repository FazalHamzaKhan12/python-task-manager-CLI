"""Unit tests for task_manager.models."""

import pytest

from task_manager.models import MAX_TITLE_LENGTH, Priority, Task, validate_title


class TestPriority:
    def test_from_str_accepts_case_insensitive_and_whitespace(self) -> None:
        assert Priority.from_str("  HIGH ") is Priority.HIGH
        assert Priority.from_str("Low") is Priority.LOW
        assert Priority.from_str("medium") is Priority.MEDIUM

    def test_from_str_rejects_invalid_value(self) -> None:
        with pytest.raises(ValueError, match="Invalid priority"):
            Priority.from_str("urgent")


class TestValidateTitle:
    def test_strips_surrounding_whitespace(self) -> None:
        assert validate_title("  Buy groceries  ") == "Buy groceries"

    @pytest.mark.parametrize("bad_title", ["", "   ", "\t\n"])
    def test_rejects_blank_or_whitespace_title(self, bad_title: str) -> None:
        with pytest.raises(ValueError, match="cannot be empty"):
            validate_title(bad_title)

    def test_accepts_exact_max_length_title(self) -> None:
        title = "a" * MAX_TITLE_LENGTH
        assert validate_title(title) == title

    def test_rejects_title_exceeding_max_length(self) -> None:
        too_long = "a" * (MAX_TITLE_LENGTH + 1)
        with pytest.raises(ValueError, match="cannot exceed"):
            validate_title(too_long)


class TestTask:
    def test_round_trip_serialization(self) -> None:
        original = Task(id=1, title="Write tests", priority=Priority.HIGH)
        restored = Task.from_dict(original.to_dict())
        assert restored == original

    @pytest.mark.parametrize("bad_id", [0, -1, True])
    def test_rejects_non_positive_or_bool_id(self, bad_id: object) -> None:
        with pytest.raises(ValueError, match="positive integer"):
            Task(id=bad_id, title="Invalid ID task")  # type: ignore[arg-type]

    def test_from_dict_rejects_missing_required_fields(self) -> None:
        with pytest.raises(ValueError, match="missing required field"):
            Task.from_dict({"id": 1})
