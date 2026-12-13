# Personal Task Manager

A student-focused **Personal Task Manager** web application built with **Python**, **Streamlit**, and **SQLite** inside an isolated Python virtual environment (`.venv`). It helps students track assignments, project deadlines, workshop activities, and examination schedules with persistent storage and live summary analytics.

---

## Features Implemented

1. **Add Task** (`Feature 1`)
   - Input fields: **Task Name**, **Priority** (`High`, `Medium`, `Low`), **Due Date**, and **Status** (`Pending`, `In Progress`, `Completed`).
   - Validates inputs and stores records persistently in `tasks.db`.
2. **View Tasks** (`Feature 2`)
   - Displays all stored tasks ordered by due date.
   - Includes search by task name, filtering by status and priority, and quick actions to update task status or delete a task.
3. **Total Tasks** (`Feature 3`)
   - Live metric card displaying the total number of tasks in the database.
4. **Pending Tasks Count** (`Feature 4`)
   - Live metric card displaying the count of tasks currently in `Pending` status (alongside `In Progress` and `Completed` counts).
5. **Status-wise Summary** (`Feature 5`)
   - Breakdown table showing count and percentage per status (`Pending`, `In Progress`, `Completed`) plus an interactive bar chart.

---

## Project Structure

```text
PersonalTaskManager/
├── app.py                   # Streamlit web application
├── db.py                    # SQLite connection, schema initialization, CRUD & summary queries
├── requirements.txt         # Pinned Python dependencies
├── tasks.db                 # SQLite database file (created automatically on startup)
├── tests/
│   └── test_db.py           # Automated pytest unit & integration tests
├── docs/
│   ├── PROMPTS.md           # Prompt engineering log (Prompts 1–4)
│   └── PROJECT_REPORT.md    # Complete assessment project report
├── screenshots/             # Captured evidence screenshots
└── README.md                # Setup, usage, and submission guide
```

---

## Database Schema (`tasks.db`)

Table: **`tasks`**

| Column | Type | Constraints | Description |
| :--- | :--- | :--- | :--- |
| `task_id` | `INTEGER` | `PRIMARY KEY AUTOINCREMENT` | Unique task identifier |
| `task_name` | `TEXT` | `NOT NULL` | Title or description of the task |
| `priority` | `TEXT` | `NOT NULL CHECK (priority IN ('High', 'Medium', 'Low'))` | Task priority level |
| `due_date` | `TEXT` | `NOT NULL` | Due date in ISO `YYYY-MM-DD` format |
| `status` | `TEXT` | `NOT NULL CHECK (status IN ('Pending', 'In Progress', 'Completed'))` | Current completion status |

---

## Setup & Running Instructions (Windows PowerShell)

### 1. Create and Activate Virtual Environment
```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

### 2. Install Dependencies
```powershell
pip install -r requirements.txt
```

### 3. Run the Streamlit Application
```powershell
streamlit run app.py
```
Then open the local URL printed in the terminal (typically `http://localhost:8501`).

### 4. Run Automated Tests
```powershell
pytest -v
```

---

## Documentation & Submission Artifacts

- **Prompt Log:** [docs/PROMPTS.md](docs/PROMPTS.md)
- **Project Report:** [docs/PROJECT_REPORT.md](docs/PROJECT_REPORT.md)
- **Screenshots Directory:** `screenshots/`
