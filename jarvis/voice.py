"""
Voice output layer for HOHO CORE.
V1 uses macOS `say` command while keeping a clean interface for future TTS engines.
"""

from __future__ import annotations

from functools import lru_cache
import shutil
import subprocess

from config import DEFAULT_VOICE


@lru_cache(maxsize=1)
def _available_voices() -> set[str]:
    say_binary = shutil.which("say")
    if not say_binary:
        return set()
    result = subprocess.run([say_binary, "-v", "?"], capture_output=True, text=True, check=False)
    if result.returncode != 0:
        return set()
    voices = set()
    for line in result.stdout.splitlines():
        name = line.split(maxsplit=1)[0].strip()
        if name:
            voices.add(name)
    return voices


def get_voice_for_language(language: str) -> str:
    """
    Map language preference to a voice with safe fallback.
    """
    preferred = {
        "en": "Samantha",
        "fr": "Thomas",
        "nl": "Xander",
    }.get(language, DEFAULT_VOICE)
    available = _available_voices()
    if not available:
        return DEFAULT_VOICE
    if preferred in available:
        return preferred
    if DEFAULT_VOICE in available:
        return DEFAULT_VOICE
    return sorted(available)[0]


def speak(text: str, voice: str | None = None) -> None:
    """
    Speak a response using macOS `say`.
    Falls back to terminal output if `say` is unavailable.
    """
    message = text.strip()
    if not message:
        return

    print(f"CORE: {message}")

    say_binary = shutil.which("say")
    if not say_binary:
        return

    selected_voice = (voice or DEFAULT_VOICE).strip() or DEFAULT_VOICE
    if _available_voices() and selected_voice not in _available_voices():
        selected_voice = get_voice_for_language("en")

    # Use explicit argument list to avoid shell injection risk.
    subprocess.run([say_binary, "-v", selected_voice, message], check=False)
