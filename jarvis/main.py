"""
Entry point for HOHO CORE desktop assistant (V1).
Input is keyboard-based for now, but architecture is ready for microphone integration.
"""

from __future__ import annotations

from actions import get_date_today, get_time_now
from brain import CoreBrain
from config import ASSISTANT_NAME
from tasks import pending_task_count
from voice import get_voice_for_language, speak


def startup_greeting(language: str, pending_tasks: int) -> str:
    time_text = get_time_now()
    date_text = get_date_today()

    if language == "fr":
        task_text = (
            f"Vous avez {pending_tasks} taches aujourd hui."
            if pending_tasks > 0
            else "Vous n avez aucune tache en attente pour aujourd hui."
        )
        return (
            f"Bonjour. Je suis {ASSISTANT_NAME}. Il est {time_text}, {date_text}. "
            f"{task_text} Comment puis-je vous aider ?"
        )
    if language == "nl":
        task_text = (
            f"Je hebt {pending_tasks} taken vandaag."
            if pending_tasks > 0
            else "Je hebt geen openstaande taken voor vandaag."
        )
        return (
            f"Hallo. Ik ben {ASSISTANT_NAME}. Het is {time_text}, {date_text}. "
            f"{task_text} Hoe kan ik helpen?"
        )

    task_text = (
        f"You have {pending_tasks} tasks today."
        if pending_tasks > 0
        else "You have no pending tasks for today."
    )
    return (
        f"Hello. I am {ASSISTANT_NAME}. It is {time_text}, {date_text}. "
        f"{task_text} How can I assist you?"
    )


def run() -> None:
    brain = CoreBrain()
    current_language = brain.get_current_language()
    greeting = startup_greeting(current_language, pending_task_count())
    speak(greeting, voice=get_voice_for_language(current_language))

    while True:
        user_text = input("You: ")
        result = brain.process_input(user_text)

        if result.should_speak and result.response:
            speak(result.response, voice=get_voice_for_language(brain.get_current_language()))

        if result.should_stop:
            break


if __name__ == "__main__":
    run()
