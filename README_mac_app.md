# HOHO CORE macOS App

This project includes a native macOS desktop wrapper for the frontend.

## 1) Run as desktop app (development)

Create local virtual environment and install dependency:

```bash
python3 -m venv .venv
.venv/bin/python -m pip install --upgrade pip
.venv/bin/python -m pip install pywebview
```

Start app:

```bash
.venv/bin/python mac_app.py
```

## 2) Build a standalone `.app` bundle

```bash
chmod +x build_mac_app.sh
./build_mac_app.sh
```

After build:

- App bundle path: `dist/HOHO CORE.app`

## Notes

- The app serves `frontend/` on a local loopback port and opens it in a native window.
- No browser chrome (tabs/address bar) is shown.
- Works on Intel and Apple Silicon as long as Python and dependencies are installed for that architecture.
