"""Streamlit AppTest integration tests for Personal Task Manager UI."""

from __future__ import annotations

from pathlib import Path

from streamlit.testing.v1 import AppTest

import db


def test_streamlit_app_renders_metrics_and_adds_task(
    tmp_path: Path, monkeypatch
) -> None:
    """Verify Streamlit UI renders metrics and adds a task through the form."""
    test_db = tmp_path / "ui_tasks.db"
    db.init_db(test_db)
    db.seed_sample_tasks(test_db)

    monkeypatch.setattr(db, "DEFAULT_DB_PATH", test_db)

    app_path = Path(__file__).resolve().parent.parent / "app.py"
    at = AppTest.from_file(str(app_path))
    at.run(timeout=15)

    assert not at.exception
    metric_values = {m.label: m.value for m in at.metric}
    assert metric_values["Total Tasks"] == "5"
    assert metric_values["Pending Tasks"] == "3"
    assert metric_values["In Progress"] == "1"
    assert metric_values["Completed"] == "1"

    # Submit a new task via the Add Task form
    at.text_input(key="add_task_name").set_value("Capstone Final Demo")
    add_btn = next(b for b in at.button if b.label == "Add Task")
    add_btn.click()
    at.run(timeout=15)

    assert not at.exception
    updated_metrics = {m.label: m.value for m in at.metric}
    assert updated_metrics["Total Tasks"] == "6"
    assert updated_metrics["Pending Tasks"] == "4"
    assert any("Capstone Final Demo" in s.value for s in at.success)
