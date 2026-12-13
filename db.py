"""SQLite persistence and analytics layer for the Personal Task Manager."""

from __future__ import annotations

import sqlite3
from datetime import date
from pathlib import Path
from typing import Any

DEFAULT_DB_PATH = Path(__file__).resolve().parent / "tasks.db"

PRIORITY_OPTIONS: tuple[str, ...] = ("High", "Medium", "Low")
STATUS_OPTIONS: tuple[str, ...] = ("Pending", "In Progress", "Completed")


def get_connection(db_path: Path | str = DEFAULT_DB_PATH) -> sqlite3.Connection:
    """Open a SQLite connection with dictionary-style row access."""
    conn = sqlite3.connect(str(db_path))
    conn.row_factory = sqlite3.Row
    return conn


def init_db(db_path: Path | str = DEFAULT_DB_PATH) -> None:
    """Create the tasks table in SQLite if it does not already exist."""
    with get_connection(db_path) as conn:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS tasks (
                task_id INTEGER PRIMARY KEY AUTOINCREMENT,
                task_name TEXT NOT NULL,
                priority TEXT NOT NULL CHECK (priority IN ('High', 'Medium', 'Low')),
                due_date TEXT NOT NULL,
                status TEXT NOT NULL CHECK (status IN ('Pending', 'In Progress', 'Completed'))
            )
            """
        )
        conn.commit()


def _validate_task_inputs(
    task_name: str,
    priority: str,
    due_date: str | date,
    status: str,
) -> tuple[str, str, str, str]:
    """Validate and normalize task fields before writing to SQLite."""
    cleaned_name = task_name.strip()
    if not cleaned_name:
        raise ValueError("Task Name cannot be empty.")
    if priority not in PRIORITY_OPTIONS:
        raise ValueError(f"Priority must be one of {PRIORITY_OPTIONS}.")
    if status not in STATUS_OPTIONS:
        raise ValueError(f"Status must be one of {STATUS_OPTIONS}.")

    if isinstance(due_date, date):
        due_date_str = due_date.isoformat()
    else:
        due_date_str = str(due_date).strip()
        # Validate ISO YYYY-MM-DD format
        date.fromisoformat(due_date_str)

    return cleaned_name, priority, due_date_str, status


def add_task(
    task_name: str,
    priority: str,
    due_date: str | date,
    status: str,
    db_path: Path | str = DEFAULT_DB_PATH,
) -> int:
    """Insert a new task into the tasks table and return its generated task_id."""
    cleaned_name, valid_priority, valid_due_date, valid_status = _validate_task_inputs(
        task_name, priority, due_date, status
    )
    init_db(db_path)
    with get_connection(db_path) as conn:
        cursor = conn.execute(
            """
            INSERT INTO tasks (task_name, priority, due_date, status)
            VALUES (?, ?, ?, ?)
            """,
            (cleaned_name, valid_priority, valid_due_date, valid_status),
        )
        conn.commit()
        return int(cursor.lastrowid)


def get_all_tasks(
    status_filter: str | None = None,
    priority_filter: str | None = None,
    search_query: str | None = None,
    db_path: Path | str = DEFAULT_DB_PATH,
) -> list[dict[str, Any]]:
    """Retrieve tasks ordered by due date and task ID, with optional filters."""
    init_db(db_path)
    clauses: list[str] = []
    params: list[Any] = []

    if status_filter and status_filter != "All":
        clauses.append("status = ?")
        params.append(status_filter)

    if priority_filter and priority_filter != "All":
        clauses.append("priority = ?")
        params.append(priority_filter)

    if search_query and search_query.strip():
        clauses.append("LOWER(task_name) LIKE ?")
        params.append(f"%{search_query.strip().lower()}%")

    where_sql = f"WHERE {' AND '.join(clauses)}" if clauses else ""
    query = f"""
        SELECT task_id, task_name, priority, due_date, status
        FROM tasks
        {where_sql}
        ORDER BY due_date ASC, task_id DESC
    """
    with get_connection(db_path) as conn:
        rows = conn.execute(query, params).fetchall()
        return [dict(row) for row in rows]


def update_task_status(
    task_id: int,
    new_status: str,
    db_path: Path | str = DEFAULT_DB_PATH,
) -> bool:
    """Update the status of an existing task. Returns True if a row was updated."""
    if new_status not in STATUS_OPTIONS:
        raise ValueError(f"Status must be one of {STATUS_OPTIONS}.")
    init_db(db_path)
    with get_connection(db_path) as conn:
        cursor = conn.execute(
            "UPDATE tasks SET status = ? WHERE task_id = ?",
            (new_status, task_id),
        )
        conn.commit()
        return cursor.rowcount > 0


def delete_task(task_id: int, db_path: Path | str = DEFAULT_DB_PATH) -> bool:
    """Delete a task by task_id. Returns True if a row was deleted."""
    init_db(db_path)
    with get_connection(db_path) as conn:
        cursor = conn.execute("DELETE FROM tasks WHERE task_id = ?", (task_id,))
        conn.commit()
        return cursor.rowcount > 0


def get_task_summary(db_path: Path | str = DEFAULT_DB_PATH) -> dict[str, Any]:
    """Compute total tasks, pending tasks count, and status-wise breakdown."""
    init_db(db_path)
    with get_connection(db_path) as conn:
        counts_rows = conn.execute(
            """
            SELECT status, COUNT(*) AS count
            FROM tasks
            GROUP BY status
            """
        ).fetchall()

    counts_map = {status: 0 for status in STATUS_OPTIONS}
    for row in counts_rows:
        counts_map[row["status"]] = int(row["count"])

    total_tasks = sum(counts_map.values())
    pending_tasks = counts_map["Pending"]
    in_progress_tasks = counts_map["In Progress"]
    completed_tasks = counts_map["Completed"]

    status_summary = [
        {"status": status, "count": counts_map[status]}
        for status in STATUS_OPTIONS
    ]

    return {
        "total_tasks": total_tasks,
        "pending_tasks": pending_tasks,
        "in_progress_tasks": in_progress_tasks,
        "completed_tasks": completed_tasks,
        "status_summary": status_summary,
    }


def seed_sample_tasks(db_path: Path | str = DEFAULT_DB_PATH) -> int:
    """Insert sample student tasks if the table is currently empty."""
    init_db(db_path)
    if get_all_tasks(db_path=db_path):
        return 0

    samples = [
        ("DBMS Lab Record Submission", "High", "2026-12-14", "Pending"),
        ("Software Engineering Mini Project", "High", "2026-12-16", "In Progress"),
        ("AI Workshop Registration & Prep", "Medium", "2026-12-18", "Pending"),
        ("Operating Systems Quiz Revision", "Medium", "2026-12-20", "Completed"),
        ("Final Exam Timetable Review", "Low", "2026-12-22", "Pending"),
    ]
    for name, priority, due, status in samples:
        add_task(name, priority, due, status, db_path=db_path)
    return len(samples)
