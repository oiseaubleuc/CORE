"""
Local macOS actions for HOHO CORE.
"""

from __future__ import annotations

from datetime import datetime
from pathlib import Path
import subprocess


def open_app(app_name: str) -> tuple[bool, str]:
    """
    Open an app by name using `open -a` on macOS.
    Returns (success, user_facing_message).
    """
    normalized = app_name.strip()
    if not normalized:
        return False, "I need an application name."

    result = subprocess.run(
        ["open", "-a", normalized],
        capture_output=True,
        text=True,
        check=False,
    )
    if result.returncode == 0:
        return True, f"Opening {normalized}."
    return False, f"I could not open {normalized}."


def open_url(url: str, label: str | None = None) -> tuple[bool, str]:
    """
    Open a URL in the default browser using macOS `open`.
    Returns (success, user_facing_message).
    """
    normalized = url.strip()
    if not normalized:
        return False, "I need a website to open."
    if not normalized.startswith(("http://", "https://")):
        normalized = f"https://{normalized}"

    result = subprocess.run(["open", normalized], capture_output=True, text=True, check=False)
    target_label = (label or normalized).strip()
    if result.returncode == 0:
        return True, f"Opening {target_label}."
    return False, f"I could not open {target_label}."


def create_folder_on_desktop(name: str) -> tuple[bool, str]:
    """
    Create a folder on user's Desktop.
    Returns (success, user_facing_message).
    """
    folder_name = name.strip()
    if not folder_name:
        return False, "Please provide a folder name."

    desktop_path = Path.home() / "Desktop"
    target = desktop_path / folder_name

    try:
        target.mkdir(parents=False, exist_ok=False)
        return True, f"Created folder {folder_name} on Desktop."
    except FileExistsError:
        return False, f"Folder {folder_name} already exists on Desktop."
    except OSError:
        return False, "I could not create that folder."


def get_time_now() -> str:
    """Return current local time in user-friendly format."""
    return datetime.now().strftime("%I:%M %p")


def get_date_today() -> str:
    """Return current local date in user-friendly format."""
    return datetime.now().strftime("%A, %B %d, %Y")
