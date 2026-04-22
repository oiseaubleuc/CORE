"""
Task management module for HOHO CORE.
Tasks are persisted in JSON for simple local state.
"""

from __future__ import annotations

import json
from typing import Any

from config import DATA_DIR, TASKS_FILE


def _ensure_storage() -> None:
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    if not TASKS_FILE.exists():
        TASKS_FILE.write_text("[]", encoding="utf-8")


def _read_tasks() -> list[dict[str, Any]]:
    _ensure_storage()
    try:
        content = TASKS_FILE.read_text(encoding="utf-8").strip()
        if not content:
            return []
        data = json.loads(content)
        if isinstance(data, list):
            return data
    except (json.JSONDecodeError, OSError):
        return []
    return []


def _write_tasks(tasks: list[dict[str, Any]]) -> bool:
    _ensure_storage()
    try:
        TASKS_FILE.write_text(json.dumps(tasks, indent=2), encoding="utf-8")
        return True
    except OSError:
        return False


def add_task(text: str) -> tuple[bool, str]:
    """Add a task to tasks.json."""
    task_text = text.strip()
    if not task_text:
        return False, "Please provide task text."

    tasks = _read_tasks()
    task_id = (max((task.get("id", 0) for task in tasks), default=0)) + 1
    tasks.append({"id": task_id, "text": task_text, "done": False})

    if _write_tasks(tasks):
        return True, f"Task added: {task_text}."
    return False, "I could not save the task."


def list_tasks() -> tuple[bool, str]:
    """List all tasks in a concise, professional style."""
    tasks = _read_tasks()
    if not tasks:
        return True, "You have no tasks."

    lines = []
    for task in tasks:
        marker = "done" if task.get("done") else "pending"
        lines.append(f"{task.get('id')}: {task.get('text')} ({marker})")
    return True, "Your tasks are: " + "; ".join(lines)


def delete_task(task_id: int) -> tuple[bool, str]:
    """Delete a task by id."""
    tasks = _read_tasks()
    kept = [t for t in tasks if t.get("id") != task_id]
    if len(kept) == len(tasks):
        return False, f"Task {task_id} was not found."

    if _write_tasks(kept):
        return True, f"Deleted task {task_id}."
    return False, "I could not update the task list."


def pending_task_count() -> int:
    """Return number of pending tasks."""
    tasks = _read_tasks()
    return sum(1 for task in tasks if not bool(task.get("done")))
