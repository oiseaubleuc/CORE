"""
Persistent assistant state (language preference, etc.).
"""

from __future__ import annotations

import json
from typing import Any

from config import DATA_DIR, DEFAULT_LANGUAGE, STATE_FILE


def _ensure_state_file() -> None:
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    if not STATE_FILE.exists():
        STATE_FILE.write_text(json.dumps({"language": DEFAULT_LANGUAGE}, indent=2), encoding="utf-8")


def _read_state() -> dict[str, Any]:
    _ensure_state_file()
    try:
        content = STATE_FILE.read_text(encoding="utf-8").strip()
        data = json.loads(content) if content else {}
        return data if isinstance(data, dict) else {}
    except (json.JSONDecodeError, OSError):
        return {"language": DEFAULT_LANGUAGE}


def _write_state(state: dict[str, Any]) -> bool:
    _ensure_state_file()
    try:
        STATE_FILE.write_text(json.dumps(state, indent=2), encoding="utf-8")
        return True
    except OSError:
        return False


def get_current_language() -> str:
    state = _read_state()
    language = str(state.get("language", DEFAULT_LANGUAGE)).lower()
    return language if language in {"en", "fr", "nl"} else DEFAULT_LANGUAGE


def set_language(language: str) -> bool:
    normalized = language.strip().lower()
    if normalized not in {"en", "fr", "nl"}:
        return False
    state = _read_state()
    state["language"] = normalized
    return _write_state(state)
