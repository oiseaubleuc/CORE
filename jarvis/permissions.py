"""
Permissions and confirmation policy for HOHO CORE.
"""

from __future__ import annotations

from config import BLOCKED, CONFIRM, SAFE


def classify_action(command: str) -> str:
    """
    Classify command safety level.
    SAFE: informational commands.
    CONFIRM: commands that change local state/system.
    BLOCKED: restricted commands.
    """
    normalized = command.lower().strip()

    blocked_keywords = [
        "delete all",
        "format disk",
        "shutdown",
        "rm -rf",
    ]
    if any(keyword in normalized for keyword in blocked_keywords):
        return BLOCKED

    confirm_prefixes = [
        "open ",
        "create a folder ",
        "add a task ",
        "delete task ",
    ]
    if any(normalized.startswith(prefix) for prefix in confirm_prefixes):
        return CONFIRM

    return SAFE


def ask_confirmation() -> bool:
    """Prompt for confirmation for sensitive actions."""
    answer = input("CORE: Do you want to confirm this action? (yes/no): ").strip().lower()
    return answer in {"yes", "y"}
