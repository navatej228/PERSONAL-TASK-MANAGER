"""Streamlit UI for the Personal Task Manager application."""

from __future__ import annotations

from datetime import date

import pandas as pd
import streamlit as st

import db
from db import (
    PRIORITY_OPTIONS,
    STATUS_OPTIONS,
    add_task,
    delete_task,
    get_all_tasks,
    get_task_summary,
    init_db,
    seed_sample_tasks,
    update_task_status,
)

st.set_page_config(
    page_title="Personal Task Manager",
    page_icon="✅",
    layout="wide",
)

# Ensure SQLite database and tasks table exist on startup.
init_db(db.DEFAULT_DB_PATH)


def render_sidebar() -> None:
    """Render sidebar controls and SQLite database status."""
    with st.sidebar:
        st.header("Student Workspace")
        st.caption(
            "Organize assignments, project deadlines, workshops, and exam schedules."
        )
        st.divider()

        st.subheader("Database Status")
        st.success(f"Connected: `{db.DEFAULT_DB_PATH.name}`")
        st.caption(f"Location: `{db.DEFAULT_DB_PATH}`")

        st.divider()
        st.subheader("Quick Demo Data")
        if st.button("Load Sample Student Tasks", width="stretch", key="seed_samples_btn"):
            inserted = seed_sample_tasks(db.DEFAULT_DB_PATH)
            if inserted > 0:
                st.success(f"Added {inserted} sample student tasks.")
                st.rerun()
            else:
                st.info("Tasks already exist in the database.")


def render_summary_metrics(summary: dict) -> None:
    """Display Feature 3 (Total Tasks) and Feature 4 (Pending Tasks Count)."""
    st.subheader("Task Summary")
    col1, col2, col3, col4 = st.columns(4)
    col1.metric("Total Tasks", summary["total_tasks"])
    col2.metric("Pending Tasks", summary["pending_tasks"])
    col3.metric("In Progress", summary["in_progress_tasks"])
    col4.metric("Completed", summary["completed_tasks"])


def render_add_task_tab() -> None:
    """Display Feature 1: Add Task form."""
    st.subheader("Add New Task")
    st.write("Enter task details below to save a new record into SQLite (`tasks.db`).")

    with st.form("add_task_form", clear_on_submit=True):
        task_name = st.text_input(
            "Task Name *",
            placeholder="e.g., Submit DBMS Assignment 3",
            max_chars=150,
            key="add_task_name",
        )
        col1, col2, col3 = st.columns(3)
        with col1:
            priority = st.selectbox("Priority *", PRIORITY_OPTIONS, index=0, key="add_task_priority")
        with col2:
            due_date = st.date_input("Due Date *", value=date.today(), key="add_task_due_date")
        with col3:
            status = st.selectbox("Status *", STATUS_OPTIONS, index=0, key="add_task_status")

        submitted = st.form_submit_button("Add Task", type="primary", width="stretch")

    if submitted:
        try:
            new_id = add_task(
                task_name=task_name,
                priority=priority,
                due_date=due_date,
                status=status,
                db_path=db.DEFAULT_DB_PATH,
            )
            st.session_state["last_added_message"] = (
                f"Task '{task_name.strip()}' added successfully (Task ID: {new_id})."
            )
            st.rerun()
        except ValueError as exc:
            st.error(str(exc))

    if "last_added_message" in st.session_state:
        st.success(st.session_state["last_added_message"])


def render_view_tasks_tab() -> None:
    """Display Feature 2: View Tasks with filters and quick status/delete actions."""
    st.subheader("View All Tasks")

    f_col1, f_col2, f_col3 = st.columns([2, 1, 1])
    with f_col1:
        search_query = st.text_input(
            "Search by Task Name",
            placeholder="Type keyword to filter tasks...",
        )
    with f_col2:
        status_filter = st.selectbox("Filter by Status", ("All", *STATUS_OPTIONS))
    with f_col3:
        priority_filter = st.selectbox("Filter by Priority", ("All", *PRIORITY_OPTIONS))

    tasks = get_all_tasks(
        status_filter=status_filter,
        priority_filter=priority_filter,
        search_query=search_query,
        db_path=db.DEFAULT_DB_PATH,
    )

    if not tasks:
        st.info(
            "No matching tasks found. Use the **Add Task** tab or click **Load Sample Student Tasks** in the sidebar."
        )
        return

    df = pd.DataFrame(tasks)
    df_display = df.rename(
        columns={
            "task_id": "Task ID",
            "task_name": "Task Name",
            "priority": "Priority",
            "due_date": "Due Date",
            "status": "Status",
        }
    )
    st.dataframe(df_display, width="stretch", hide_index=True)

    st.divider()
    st.subheader("Manage Selected Task")
    task_labels = {
        f"#{t['task_id']} — {t['task_name']} ({t['status']})": t for t in tasks
    }
    selected_label = st.selectbox("Select a task to update or delete", list(task_labels.keys()))
    selected_task = task_labels[selected_label]

    m_col1, m_col2, m_col3 = st.columns([2, 1, 1])
    with m_col1:
        new_status = st.selectbox(
            "New Status",
            STATUS_OPTIONS,
            index=STATUS_OPTIONS.index(selected_task["status"]),
            key=f"status_select_{selected_task['task_id']}",
        )
    with m_col2:
        st.write("")
        st.write("")
        if st.button("Update Status", width="stretch", key="update_status_btn"):
            if update_task_status(selected_task["task_id"], new_status, db.DEFAULT_DB_PATH):
                st.success(
                    f"Updated Task #{selected_task['task_id']} status to '{new_status}'."
                )
                st.rerun()
    with m_col3:
        st.write("")
        st.write("")
        if st.button("Delete Task", type="secondary", width="stretch", key="delete_task_btn"):
            if delete_task(selected_task["task_id"], db.DEFAULT_DB_PATH):
                st.warning(f"Deleted Task #{selected_task['task_id']}.")
                st.rerun()


def render_status_summary_tab(summary: dict) -> None:
    """Display Feature 5: Status-wise Summary table and chart."""
    st.subheader("Status-wise Summary")

    total = summary["total_tasks"]
    rows = []
    for item in summary["status_summary"]:
        count = item["count"]
        pct = round((count / total) * 100, 1) if total > 0 else 0.0
        rows.append(
            {
                "Status": item["status"],
                "Task Count": count,
                "Percentage (%)": pct,
            }
        )

    summary_df = pd.DataFrame(rows)

    col_left, col_right = st.columns([1, 1.3])
    with col_left:
        st.markdown("#### Status Breakdown Table")
        st.dataframe(summary_df, width="stretch", hide_index=True)

    with col_right:
        st.markdown("#### Tasks by Status")
        chart_df = summary_df.set_index("Status")[["Task Count"]]
        st.bar_chart(chart_df)


def main() -> None:
    """Run the Personal Task Manager Streamlit app."""
    render_sidebar()

    st.title("Personal Task Manager")
    st.caption("Student Productivity & Deadline Tracker powered by Python, Streamlit & SQLite")

    summary = get_task_summary(db.DEFAULT_DB_PATH)
    render_summary_metrics(summary)
    st.divider()

    tab_view, tab_add, tab_summary = st.tabs(
        ["View Tasks", "Add Task", "Status-wise Summary"]
    )
    with tab_view:
        render_view_tasks_tab()
    with tab_add:
        render_add_task_tab()
    with tab_summary:
        render_status_summary_tab(summary)


if __name__ == "__main__":
    main()
