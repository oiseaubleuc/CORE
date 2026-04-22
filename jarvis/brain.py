"""
Command parsing and orchestration logic for HOHO CORE.
Designed to be extensible for future speech input and plugin actions.
"""

from __future__ import annotations

import re

from actions import create_folder_on_desktop, get_date_today, get_time_now, open_app, open_url
from config import DEFAULT_LANGUAGE, WAKE_WORD
from permissions import ask_confirmation, classify_action
from state import get_current_language as state_get_current_language
from state import set_language as state_set_language
from tasks import add_task, delete_task, list_tasks
from weather import get_weather_summary


class CommandResult:
    """Simple command result model."""

    def __init__(self, response: str, should_stop: bool = False, should_speak: bool = True):
        self.response = response
        self.should_stop = should_stop
        self.should_speak = should_speak


class CoreBrain:
    """Main assistant brain for handling user text commands."""

    def __init__(self, wake_word: str = WAKE_WORD, interactive_confirm: bool = True):
        self.wake_word = wake_word.lower().strip()
        self.interactive_confirm = interactive_confirm
        self.language = state_get_current_language()
        self.alias_apps = {
            "safari": "Safari",
            "cursor": "Cursor",
        }
        self.alias_sites = {
            "youtube": "youtube.com",
            "google": "google.com",
            "gmail": "mail.google.com",
            "github": "github.com",
        }
        self._follow_up_index = 0

    def _normalize(self, user_input: str) -> str:
        return " ".join(user_input.strip().lower().split())

    def _remove_wake_word(self, normalized: str) -> str:
        return normalized[len(self.wake_word) :].strip()

    def _extract_with_prefix(self, command: str, prefix: str) -> str:
        return command[len(prefix) :].strip()

    def get_current_language(self) -> str:
        return self.language

    def set_language(self, language: str) -> bool:
        if state_set_language(language):
            self.language = language
            return True
        return False

    def _t(self, key: str, **kwargs) -> str:
        messages = {
            "en": {
                "listening": "Listening.",
                "blocked": "This action is blocked.",
                "canceled": "Action canceled.",
                "requires_confirmation": "This action requires confirmation in interactive mode.",
                "hello": "Hello. How can I assist you?",
                "time": "It is {time}.",
                "date": "Today is {date}.",
                "stopping": "Stopping HOHO CORE.",
                "unknown": "I did not fully understand that. Please speak more clearly or try again. You can also say: switch to French, switch to Dutch, or switch to English.",
                "switch_ok_en": "Language switched to English.",
                "switch_ok_fr": "La langue a ete changee en francais.",
                "switch_ok_nl": "De taal is gewijzigd naar Nederlands.",
                "switch_fail": "I could not change the language.",
            },
            "fr": {
                "listening": "Je vous ecoute.",
                "blocked": "Cette action est bloquee.",
                "canceled": "Action annulee.",
                "requires_confirmation": "Cette action demande une confirmation en mode interactif.",
                "hello": "Bonjour. Comment puis-je vous aider ?",
                "time": "Il est {time}.",
                "date": "Nous sommes le {date}.",
                "stopping": "Arret de HOHO CORE.",
                "unknown": "Je n ai pas bien compris. Peux-tu parler plus clairement ou reessayer ? Tu peux aussi dire : passe en francais, passe en neerlandais, ou passe en anglais.",
                "switch_ok_en": "Language switched to English.",
                "switch_ok_fr": "La langue a ete changee en francais.",
                "switch_ok_nl": "De taal is gewijzigd naar Nederlands.",
                "switch_fail": "Je n ai pas pu changer la langue.",
            },
            "nl": {
                "listening": "Ik luister.",
                "blocked": "Deze actie is geblokkeerd.",
                "canceled": "Actie geannuleerd.",
                "requires_confirmation": "Deze actie vereist bevestiging in interactieve modus.",
                "hello": "Hallo. Hoe kan ik helpen?",
                "time": "Het is {time}.",
                "date": "Vandaag is het {date}.",
                "stopping": "HOHO CORE wordt gestopt.",
                "unknown": "Ik heb dat niet goed begrepen. Kan je duidelijker spreken of het opnieuw proberen? Je kan ook zeggen: schakel naar Frans, schakel naar Engels, of schakel naar Nederlands.",
                "switch_ok_en": "Language switched to English.",
                "switch_ok_fr": "La langue a ete changee en francais.",
                "switch_ok_nl": "De taal is gewijzigd naar Nederlands.",
                "switch_fail": "Ik kon de taal niet wijzigen.",
            },
        }
        pack = messages.get(self.language, messages[DEFAULT_LANGUAGE])
        template = pack.get(key, messages[DEFAULT_LANGUAGE].get(key, ""))
        return template.format(**kwargs)

    def _normalize_open_target(self, target: str) -> str:
        # Remove filler words often produced by voice transcription.
        cleaned = target.strip().lower()
        for suffix in (" now", " please", " for me"):
            if cleaned.endswith(suffix):
                cleaned = cleaned[: -len(suffix)].strip()
        return cleaned

    def _match_language_switch(self, command: str) -> str | None:
        switch_commands = {
            "en": {
                "switch to english",
                "change language to english",
                "set language english",
                "passe en anglais",
                "passer en anglais",
                "schakel naar engels",
            },
            "fr": {
                "switch to french",
                "change language to french",
                "set language french",
                "passe en francais",
                "passer en francais",
                "schakel naar frans",
            },
            "nl": {
                "switch to dutch",
                "change language to dutch",
                "set language dutch",
                "passe en neerlandais",
                "passer en neerlandais",
                "schakel naar nederlands",
            },
        }
        for language, phrases in switch_commands.items():
            if command in phrases:
                return language
        return None

    def _next_follow_up_question(self) -> str:
        questions = [
            "What is the main thing that is on your mind right now?",
            "When did this feeling become strongest for you?",
            "What would make today feel 10 percent better?",
            "Would you like a short plan, or do you want to talk it through first?",
            "What do you need most right now: clarity, calm, or action?",
        ]
        question = questions[self._follow_up_index % len(questions)]
        self._follow_up_index += 1
        return question

    def _is_psychological_prompt(self, command: str) -> bool:
        keywords = (
            "i feel",
            "i am feeling",
            "im feeling",
            "i am stressed",
            "i am anxious",
            "i am sad",
            "i feel tired",
            "i feel lost",
            "help me",
            "can we talk",
            "talk to me",
            "lets talk",
            "i need advice",
            "i feel overwhelmed",
            "i am overwhelmed",
            "i am not okay",
        )
        return any(keyword in command for keyword in keywords)

    def _psychological_response(self, command: str) -> str:
        text = command.lower()
        if "stressed" in text or "overwhelmed" in text:
            lead = "I hear you. It sounds like pressure is building up."
        elif "anxious" in text or "worried" in text:
            lead = "Thank you for sharing that. Anxiety can feel intense and isolating."
        elif "sad" in text or "down" in text:
            lead = "I hear you. That sounds emotionally heavy."
        elif "angry" in text or "frustrated" in text:
            lead = "Understood. That frustration makes sense in this situation."
        else:
            lead = "I am here with you. Thank you for being open."

        return f"{lead} {self._next_follow_up_question()}"

    def _permission_gate(self, command_without_wake: str) -> CommandResult | None:
        level = classify_action(command_without_wake)
        if level == "BLOCKED":
            return CommandResult(self._t("blocked"))
        if level == "CONFIRM":
            if not self.interactive_confirm:
                # API/web mode has no interactive stdin prompt, so auto-approve here.
                return None
            if not ask_confirmation():
                return CommandResult(self._t("canceled"))
        return None

    def process_input(self, user_input: str) -> CommandResult:
        """
        Process one user input and return a command result.
        Any input without wake word is ignored.
        """
        normalized = self._normalize(user_input)
        if not normalized:
            return CommandResult("", should_speak=False)

        if not normalized.startswith(self.wake_word):
            # Strict wake-word enforcement.
            return CommandResult("", should_speak=False)

        command = self._remove_wake_word(normalized)
        if not command:
            return CommandResult(self._t("listening"))

        language_target = self._match_language_switch(command)
        if language_target:
            if self.set_language(language_target):
                switch_key = {"en": "switch_ok_en", "fr": "switch_ok_fr", "nl": "switch_ok_nl"}[language_target]
                return CommandResult(self._t(switch_key))
            return CommandResult(self._t("switch_fail"))

        permission_result = self._permission_gate(command)
        if permission_result:
            return permission_result

        # Greetings
        if command in {"hello", "bonjour", "hallo"}:
            return CommandResult(f"{self._t('hello')} {self._next_follow_up_question()}")

        # Time / date / weather
        if command in {"what time is it", "time", "current time", "quelle heure est il", "hoe laat is het"}:
            return CommandResult(self._t("time", time=get_time_now()))
        if command in {
            "what is the date",
            "date",
            "today's date",
            "what is the date today",
            "what is todays date",
            "quelle est la date d aujourd hui",
            "wat is de datum van vandaag",
            "what is today s date",
        }:
            return CommandResult(self._t("date", date=get_date_today()))
        if command in {"weather", "what is the weather"}:
            return CommandResult(get_weather_summary())

        # Stop
        if command in {"stop", "exit", "quit"}:
            return CommandResult(self._t("stopping"), should_stop=True)

        # Open app
        if command.startswith("open "):
            app_raw = self._extract_with_prefix(command, "open ")
            target = self._normalize_open_target(app_raw)
            if target in self.alias_sites:
                _, message = open_url(self.alias_sites[target], label=target.title())
                return CommandResult(message)
            if target.startswith(("http://", "https://")) or "." in target:
                _, message = open_url(target, label=target)
                return CommandResult(message)

            app_name = self.alias_apps.get(target, target.title())
            _, message = open_app(app_name)
            return CommandResult(message)

        # Conversation mode for reflective psychological dialogue.
        if self._is_psychological_prompt(command):
            return CommandResult(self._psychological_response(command))

        # Create folder (supports flexible phrase: "create a folder client x")
        if command.startswith("create a folder "):
            folder_name = self._extract_with_prefix(command, "create a folder ")
            success, message = create_folder_on_desktop(folder_name)
            return CommandResult(message if success else message)

        # Tasks
        if command in {"what are my tasks", "list tasks", "show tasks"}:
            _, message = list_tasks()
            return CommandResult(message)

        if command.startswith("add a task "):
            task_text = self._extract_with_prefix(command, "add a task ")
            _, message = add_task(task_text)
            return CommandResult(message)

        # Optional delete syntax for task management completeness.
        delete_match = re.match(r"delete task\s+(\d+)$", command)
        if delete_match:
            task_id = int(delete_match.group(1))
            _, message = delete_task(task_id)
            return CommandResult(message)

        return CommandResult(f"{self._t('unknown')} {self._next_follow_up_question()}")
