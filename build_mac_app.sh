#!/usr/bin/env bash
set -euo pipefail

# Build HOHO CORE as a native macOS .app bundle.
# Usage:
#   chmod +x build_mac_app.sh
#   ./build_mac_app.sh

# Use local virtual environment to avoid macOS/Homebrew PEP 668 issues.
if [ ! -d ".venv" ]; then
  python3 -m venv .venv
fi

.venv/bin/python -m pip install --upgrade pip
.venv/bin/python -m pip install pywebview pyinstaller

# Clean previous artifacts for predictable output.
rm -rf build dist
rm -f HOHO-CORE.spec

.venv/bin/pyinstaller \
  --noconfirm \
  --windowed \
  --name "HOHO CORE" \
  --add-data "frontend:frontend" \
  mac_app.py

echo ""
echo "Build complete."
echo "Open: dist/HOHO CORE.app"
