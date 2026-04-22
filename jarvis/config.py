"""
Configuration for HOHO CORE.
Centralized constants keep the architecture scalable.
"""

from pathlib import Path


ASSISTANT_NAME = "HOHO CORE"
WAKE_WORD = "core"
DEFAULT_LANGUAGE = "en"
DEFAULT_VOICE = "Ava"

# Project paths
BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data"
TASKS_FILE = DATA_DIR / "tasks.json"
STATE_FILE = DATA_DIR / "state.json"

# Permissions levels
SAFE = "SAFE"
CONFIRM = "CONFIRM"
BLOCKED = "BLOCKED"

# Voice options documented for easy switching.
SUPPORTED_VOICES = ("Samantha", "Ava", "Daniel", "Karen", "Moira")
