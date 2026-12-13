"""Automated unit and integration tests for the Personal Task Manager database layer."""

from __future__ import annotations

import sqlite3
from datetime import date
from pathlib import Path

import pytest

from db import (
    STATUS_OPTIONS,
    add_task,
    delete_task,
    get_all_tasks,
    get_task_summary,
    init_db,
    seed_sample_tasks,
    update_task_status,
)


@pytest.fixture()
def temp_db(tmp_path: Path) -> Path:
    """Create an isolated temporary SQLite database path per test."""
    db_file = tmp_path / "tasks.db"
    init_db(db_file)
    return db_file


def test_init_db_creates_tasks_table_with_expected_columns(temp_db: Path) -> None:
    """Verify tasks.db and tasks table schema match assessment requirements."""
    assert temp_db.exists()
    with sqlite3.connect(temp_db) as conn:
        columns = [row[1] for row in conn.execute("PRAGMA table_info(tasks)").fetchall()]
    assert columns == ["task_id", "task_name", "priority", "due_date", "status"]


def test_add_task_and_view_tasks(temp_db: Path) -> None:
    """Verify Feature 1 (Add Task) and Feature 2 (View Tasks)."""
    task_id = add_task(
        task_name="  Prepare DBMS Presentation  ",
        priority="High",
        due_date=date(2026, 12, 15),
        status="Pending",
        db_path=temp_db,
    )
    assert task_id == 1

    tasks = get_all_tasks(db_path=temp_db)
    assert len(tasks) == 1
    assert tasks[0] == {
        "task_id": 1,
        "task_name": "Prepare DBMS Presentation",
        "priority": "High",
        "due_date": "2026-12-15",
        "status": "Pending",
    }


@pytest.mark.parametrize(
    "task_name,priority,due_date,status",
    [
        ("", "High", "2026-12-15", "Pending"),
        ("   ", "Medium", "2026-12-15", "Pending"),
        ("Valid Name", "Urgent", "2026-12-15", "Pending"),
        ("Valid Name", "Low", "2026-12-15", "Unknown"),
        ("Valid Name", "Low", "15-12-2026", "Pending"),
    ],
)
def test_add_task_validation_errors(
    temp_db: Path,
    task_name: str,
    priority: str,
    due_date: str,
    status: str,
) -> None:
    """Verify invalid task fields raise ValueError."""
    with pytest.raises(ValueError):
        add_task(task_name, priority, due_date, status, db_path=temp_db)


def test_filters_and_search_in_view_tasks(temp_db: Path) -> None:
    """Verify status, priority, and keyword filtering in get_all_tasks."""
    add_task("Math Assignment", "High", "2026-12-14", "Pending", db_path=temp_db)
    add_task("Physics Lab", "Medium", "2026-12-15", "In Progress", db_path=temp_db)
    add_task("History Essay", "Low", "2026-12-16", "Completed", db_path=temp_db)

    assert len(get_all_tasks(status_filter="Pending", db_path=temp_db)) == 1
    assert len(get_all_tasks(priority_filter="Medium", db_path=temp_db)) == 1
    filtered = get_all_tasks(search_query="lab", db_path=temp_db)
    assert len(filtered) == 1
    assert filtered[0]["task_name"] == "Physics Lab"


def test_summary_metrics_and_status_wise_breakdown(temp_db: Path) -> None:
    """Verify Features 3, 4, and 5 (Total, Pending, and Status-wise Summary)."""
    empty_summary = get_task_summary(db_path=temp_db)
    assert empty_summary["total_tasks"] == 0
    assert empty_summary["pending_tasks"] == 0
    assert [row["count"] for row in empty_summary["status_summary"]] == [0, 0, 0]

    add_task("Task 1", "High", "2026-12-12", "Pending", db_path=temp_db)
    add_task("Task 2", "Medium", "2026-12-13", "Pending", db_path=temp_db)
    add_task("Task 3", "Low", "2026-12-14", "In Progress", db_path=temp_db)
    add_task("Task 4", "High", "2026-12-15", "Completed", db_path=temp_db)

    summary = get_task_summary(db_path=temp_db)
    assert summary["total_tasks"] == 4
    assert summary["pending_tasks"] == 2
    assert summary["in_progress_tasks"] == 1
    assert summary["completed_tasks"] == 1
    assert summary["status_summary"] == [
        {"status": "Pending", "count": 2},
        {"status": "In Progress", "count": 1},
        {"status": "Completed", "count": 1},
    ]
    assert tuple(row["status"] for row in summary["status_summary"]) == STATUS_OPTIONS


def test_update_status_and_delete_task(temp_db: Path) -> None:
    """Verify status updates and task deletion reflect in summary counts."""
    tid = add_task("Workshop Slides", "Medium", "2026-12-18", "Pending", db_path=temp_db)
    assert update_task_status(tid, "Completed", db_path=temp_db) is True
    summary = get_task_summary(db_path=temp_db)
    assert summary["pending_tasks"] == 0
    assert summary["completed_tasks"] == 1

    assert delete_task(tid, db_path=temp_db) is True
    assert get_task_summary(db_path=temp_db)["total_tasks"] == 0


def test_seed_sample_tasks_only_when_empty(temp_db: Path) -> None:
    """Verify sample seeding populates empty database once and does not duplicate."""
    first = seed_sample_tasks(db_path=temp_db)
    second = seed_sample_tasks(db_path=temp_db)
    assert first == 5
    assert second == 0
    assert get_task_summary(db_path=temp_db)["total_tasks"] == 5
