# Project Report: Personal Task Manager

## 1. Problem Statement

Students routinely juggle multiple academic responsibilities—including assignments, project deadlines, workshop registrations, and examination schedules. Without a centralized, structured tracker, important deadlines are easily missed and pending workloads become difficult to prioritize.

The **Personal Task Manager** addresses this problem by providing a lightweight, persistent, and easy-to-use web application built with **Python**, **Streamlit**, and **SQLite** inside an isolated Python virtual environment (`.venv`). It enables students to add tasks with priorities and due dates, inspect and filter all stored tasks, monitor total and pending workloads at a glance, and analyze progress across completion statuses.

---

## 2. Features Implemented

| Feature | Implementation Details | Source Files |
| :--- | :--- | :--- |
| **Feature 1: Add Task** | Interactive Streamlit form (`add_task_form`) accepting **Task Name**, **Priority** (`High`, `Medium`, `Low`), **Due Date** (calendar date picker), and **Status** (`Pending`, `In Progress`, `Completed`). Rejects empty/whitespace task names and persists valid records to SQLite via `add_task()`. | [app.py](../app.py), [db.py](../db.py) |
| **Feature 2: View Tasks** | Interactive table displaying `Task ID`, `Task Name`, `Priority`, `Due Date`, and `Status` ordered by `due_date ASC, task_id DESC`. Includes live search by task name, filtering by status and priority, plus controls to update task status or delete a task. | [app.py](../app.py), [db.py](../db.py) |
| **Feature 3: Total Tasks** | Top-level KPI card (`st.metric("Total Tasks", ...)`) computed directly from SQLite via `get_task_summary()`. | [app.py](../app.py), [db.py](../db.py) |
| **Feature 4: Pending Tasks Count** | Top-level KPI card (`st.metric("Pending Tasks", ...)`) tracking tasks with status `'Pending'`, displayed alongside `In Progress` and `Completed` counts. | [app.py](../app.py), [db.py](../db.py) |
| **Feature 5: Status-wise Summary** | Dedicated **Status-wise Summary** tab using SQL `GROUP BY status` aggregation to display a breakdown table (Status, Task Count, Percentage) and a Streamlit bar chart (`st.bar_chart`). | [app.py](../app.py), [db.py](../db.py) |

---

## 3. Database Design

- **Database Engine:** SQLite (`sqlite3` standard library)
- **Database File:** `tasks.db`
- **Table Name:** `tasks`

### Schema Definition (`CREATE TABLE`)

```sql
CREATE TABLE IF NOT EXISTS tasks (
    task_id INTEGER PRIMARY KEY AUTOINCREMENT,
    task_name TEXT NOT NULL,
    priority TEXT NOT NULL CHECK (priority IN ('High', 'Medium', 'Low')),
    due_date TEXT NOT NULL,
    status TEXT NOT NULL CHECK (status IN ('Pending', 'In Progress', 'Completed'))
)
```

### Column Specification

| Column | Data Type | Constraints | Purpose |
| :--- | :--- | :--- | :--- |
| `task_id` | `INTEGER` | `PRIMARY KEY AUTOINCREMENT` | Unique numeric ID assigned automatically |
| `task_name` | `TEXT` | `NOT NULL` | Student task title |
| `priority` | `TEXT` | `NOT NULL`, `CHECK` (`High`, `Medium`, `Low`) | Urgency level |
| `due_date` | `TEXT` | `NOT NULL` | Target completion date (`YYYY-MM-DD`) |
| `status` | `TEXT` | `NOT NULL`, `CHECK` (`Pending`, `In Progress`, `Completed`) | Current task state |

All database queries in `db.py` use parameterized SQL statements (`?` placeholders) to prevent SQL injection and ensure clean transaction commits.

---

## 4. Screenshots

### 4.1 SQLite Database Successfully Created (`tasks.db`)
![SQLite Database Created](../screenshots/1_database_created.png)

### 4.2 UI Screenshots (Live App at `http://localhost:8501`)
Capture or inspect the remaining four views directly in the running Streamlit application:
- **Record Added Successfully:** Open the **Add Task** tab, submit a task, and capture the green confirmation banner (`Task '<name>' added successfully (Task ID: <id>).`).
- **View Records Page:** Open the **View Tasks** tab showing the populated dataframe and filters.
- **Summary Calculation:** Capture the top **Task Summary** KPI cards (**Total Tasks**, **Pending Tasks**, **In Progress**, **Completed**).
- **Category / Status Summary:** Open the **Status-wise Summary** tab showing the breakdown table and bar chart.

---

## 5. Prompts Used

All structured prompts used across Requirements Analysis, Database Design, Application Generation, Validation/Testing Improvements, and Documentation are preserved in [docs/PROMPTS.md](PROMPTS.md):

1. **Prompt 1 — Requirements Generation:** Defined student user workflows, 5 mandatory features, validation rules, and edge cases.
2. **Prompt 2 — Database Design:** Designed `tasks.db`, `tasks` schema with `CHECK` constraints, and modular `db.py` functions.
3. **Prompt 3 — Application Development:** Generated the Streamlit multi-tab dashboard (`app.py`) with KPI metrics, CRUD operations, and bar chart visualization.
4. **Prompt 4 — Improvement Prompts:** Refined whitespace validation, zero-count status completeness, `st.session_state` feedback banners, `pytest` + `AppTest` automation, and project documentation.

---

## 6. Testing Performed

### Automated Test Suite (`pytest`)
Executed `.\.venv\Scripts\pytest.exe -v` inside the project virtual environment:

- **Database & Business Logic (`tests/test_db.py` — 11 tests):**
  - Verified `tasks.db` initialization and exact column schema (`task_id`, `task_name`, `priority`, `due_date`, `status`).
  - Verified task insertion and retrieval (`add_task`, `get_all_tasks`).
  - Verified validation errors (`ValueError`) for empty/whitespace names, invalid priorities, invalid statuses, and invalid date formats.
  - Verified status, priority, and keyword search filtering.
  - Verified total tasks, pending tasks count, and status-wise breakdown (`get_task_summary`).
  - Verified status updates (`update_task_status`), deletion (`delete_task`), and idempotent sample seeding (`seed_sample_tasks`).
- **Streamlit UI Integration (`tests/test_app.py` — 1 test):**
  - Verified via `streamlit.testing.v1.AppTest` that `app.py` renders initial KPI metrics (`Total Tasks = 5`, `Pending Tasks = 3`, `In Progress = 1`, `Completed = 1`) and updates metrics (`Total Tasks = 6`, `Pending Tasks = 4`) with a success banner when submitting a new task through the form.
- **Result:** **12 passed in 4.66s** (0 failures).

### Server Health Check
- Verified Streamlit server startup and HTTP health endpoint (`/_stcore/health`) returning `HTTP/1.1 200 OK` (`ok`).

---

## 7. Learning Outcomes

1. **Prompt-Driven Software Engineering:** Learned how decomposing prompts into Requirements, Schema Design, Code Generation, and Iterative Improvement produces modular, maintainable software faster.
2. **SQLite Schema & Query Design:** Practiced enforcing data integrity at the database level (`PRIMARY KEY AUTOINCREMENT`, `NOT NULL`, `CHECK` constraints) alongside parameterized SQL queries and `GROUP BY` aggregations.
3. **Rapid UI Prototyping with Streamlit:** Built an interactive multi-tab dashboard with KPI metrics, validated forms, filtered dataframes, and charts in pure Python.
4. **Environment Isolation & Automated Verification:** Used a dedicated `.venv` virtual environment, pinned dependencies in `requirements.txt`, and validated both backend logic and Streamlit UI interactions with `pytest` and `AppTest`.
