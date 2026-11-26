<h1 align="center">HOHO CORE</h1>
<p align="center">
  <b>Voice-controlled personal assistant for macOS</b><br/>
  A trilingual (EN / FR / NL) desktop assistant with a wake word, a safety layer for system actions, and a native app window.
</p>

<p align="center">
  <img src="https://img.shields.io/badge/Python-3.10+-3776AB?style=flat-square&logo=python&logoColor=white" />
  <img src="https://img.shields.io/badge/Flask-API-000000?style=flat-square&logo=flask&logoColor=white" />
  <img src="https://img.shields.io/badge/JavaScript-frontend-F7DF1E?style=flat-square&logo=javascript&logoColor=black" />
  <img src="https://img.shields.io/badge/pywebview-desktop-2C3E50?style=flat-square" />
  <img src="https://img.shields.io/badge/macOS-Intel%20%7C%20Apple%20Silicon-000000?style=flat-square&logo=apple&logoColor=white" />
</p>

---

## Features

- **Wake word** — commands start with *"core"*, e.g. *"core, what time is it?"*
- **Three languages** — switch between English, French and Dutch by voice; replies and the spoken voice follow the active language, and the choice is remembered between sessions.
- **Spoken replies** — uses native macOS voices (Ava, Samantha, Daniel, Karen, Moira).
- **System actions** — open apps and websites, create folders on the desktop.
- **Task list** — add, list and delete tasks; pending tasks are announced at startup.
- **Everyday answers** — time, date and weather *(weather is simulated in v1)*.
- **Animated interface** — a visual core that reacts to four states: idle, listening, thinking, speaking.

## Safety by design

Every command is classified before it runs:

| Level | Examples | Behaviour |
|---|---|---|
| `SAFE` | time, date, weather, list tasks | Executes immediately |
| `CONFIRM` | open an app, create a folder, add / delete a task | Asks for confirmation first |
| `BLOCKED` | `delete all`, `format disk`, `shutdown`, `rm -rf` | Always refused |

## Architecture

```
┌──────────────────────┐     POST /command      ┌─────────────────────────┐
│  frontend/           │ ─────────────────────▶ │  jarvis/api.py (Flask)  │
│  index.html, app.js  │ ◀───────────────────── │  127.0.0.1:5050         │
│  animated UI + voice │        JSON reply      └────────────┬────────────┘
└──────────▲───────────┘                                     │
           │ native window                                   ▼
┌──────────┴───────────┐                        ┌─────────────────────────┐
│  mac_app.py          │                        │  brain.py               │
│  pywebview wrapper   │                        │  intent parsing, i18n   │
└──────────────────────┘                        └──┬──────┬──────┬────────┘
                                                   ▼      ▼      ▼
                                          permissions  actions  tasks / state
```

| Module | Responsibility |
|---|---|
| `brain.py` | Parses commands, strips the wake word, routes intents, handles translations |
| `permissions.py` | Classifies each command as SAFE / CONFIRM / BLOCKED |
| `actions.py` | macOS actions: open apps and URLs, create folders, time and date |
| `tasks.py` | Persistent task list (`data/tasks.json`) |
| `state.py` | Persistent settings such as language (`data/state.json`) |
| `voice.py` | Text-to-speech with macOS `say`, voice picked per language |
| `api.py` | HTTP API used by the frontend (`/health`, `/command`) |
| `main.py` | Terminal mode with startup greeting |
| `config.py` | Central configuration: name, wake word, voices, paths |

## Getting started

Requirements: macOS, Python 3.10+.

```bash
git clone https://github.com/oiseaubleuc/CORE.git
cd CORE
python3 -m venv .venv
.venv/bin/pip install flask pywebview
```

**1. Start the assistant API**

```bash
cd jarvis
../.venv/bin/python api.py          # http://127.0.0.1:5050
```

**2. Open the desktop app** (in a second terminal, from the repository root)

```bash
.venv/bin/python mac_app.py
```

**Or use the terminal mode only**

```bash
cd jarvis
../.venv/bin/python main.py
```

The API port can be changed with the `CORE_API_PORT` environment variable.

## Build a standalone macOS app

```bash
chmod +x build_mac_app.sh
./build_mac_app.sh                 # output: dist/HOHO CORE.app
```

More details in [`README_mac_app.md`](README_mac_app.md).

---

<p align="center">Built by <a href="https://github.com/oiseaubleuc">Hoho</a> · Belgium</p>
