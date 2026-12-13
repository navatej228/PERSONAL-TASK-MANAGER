# Prompt Engineering Log — Personal Task Manager

This document records the structured prompts used during the AI-assisted software engineering workflow for the **Personal Task Manager** application.

---

## Prompt 1 — Requirements Generation & Analysis

**Prompt:**
> Analyze the business scenario for a Student Personal Task Manager built with Python, Streamlit, and SQLite. Define clear functional requirements (Add Task with Task Name, Priority, Due Date, and Status; View Tasks; Total Tasks; Pending Tasks Count; Status-wise Summary), non-functional requirements (input validation, persistent storage, responsive UI), and edge cases (empty task names, invalid dates, empty database state). Output a structured specification ready for database and UI implementation.

**Outcome:**
- Defined core user workflows for students tracking assignments, project deadlines, workshops, and exam schedules.
- Standardized allowed values:
  - Priority: `High`, `Medium`, `Low`
  - Status: `Pending`, `In Progress`, `Completed`
- Identified edge cases: blank task names, SQL injection prevention via parameterized queries, empty table state handling, and consistent ISO date formatting (`YYYY-MM-DD`).

---

## Prompt 2 — Database Design

**Prompt:**
> Design a normalized SQLite database schema for `tasks.db` containing a `tasks` table with columns `task_id`, `task_name`, `priority`, `due_date`, and `status`. Include `INTEGER PRIMARY KEY AUTOINCREMENT` for `task_id`, `NOT NULL` and `CHECK` constraints for `priority` and `status`, and write a modular Python database access layer (`db.py`) with functions `init_db()`, `add_task()`, `get_all_tasks()`, `update_task_status()`, `delete_task()`, and `get_task_summary()` using parameterized SQL queries.

**Outcome:**
- Created `db.py` with `tasks.db` initialization (`init_db`), schema constraints, validation helper `_validate_task_inputs`, CRUD operations, and SQL aggregation (`GROUP BY status`) for summary metrics.

---

## Prompt 3 — Application Development (Code Generation)

**Prompt:**
> Build a clean, user-friendly Streamlit application (`app.py`) connected to `db.py` and `tasks.db`. Display top-level KPI metrics for Total Tasks, Pending Tasks, In Progress Tasks, and Completed Tasks. Organize the interface into three tabs:
> 1. **View Tasks**: searchable and filterable table (by Status and Priority) plus controls to update status or delete a selected task.
> 2. **Add Task**: form with Task Name, Priority dropdown, Due Date picker, and Status dropdown, showing validation errors or a success confirmation message.
> 3. **Status-wise Summary**: breakdown table with counts and percentages alongside a bar chart.
> Also add a sidebar showing SQLite database connection status and a button to load sample student tasks.

**Outcome:**
- Generated `app.py` implementing all 5 mandatory functional features with immediate SQLite persistence and live UI updates via `st.rerun()`.

---

## Prompt 4 — Improvement & Refinement Prompts

### Prompt 4A — Validation & Empty-State UX Improvement
> Review `db.py` and `app.py` for edge cases. Ensure whitespace-only task names are rejected with a clear `st.error()` message, ensure status-wise summaries always include all three statuses (`Pending`, `In Progress`, `Completed`) even when count is `0`, and preserve the confirmation banner after `st.rerun()` when adding a task using `st.session_state`.

### Prompt 4B — Automated Test Suite Generation
> Write a comprehensive `pytest` test suite in `tests/test_db.py` using `tmp_path` fixtures to verify `tasks.db` table schema (`PRAGMA table_info(tasks)`), task insertion, validation error handling, status/priority/search filters, total and pending counts, status-wise summary calculations, status updates, and task deletion.

### Prompt 4C — Documentation & Submission Readiness
> Generate `README.md` and `docs/PROJECT_REPORT.md` covering all required sections: Problem Statement, Features Implemented, Database Design, Screenshots, Prompts Used, Testing Performed, and Learning Outcomes, plus instructions for running inside the `.venv` virtual environment.
