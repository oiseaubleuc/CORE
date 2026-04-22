"""
Flask API for HOHO CORE frontend integration.
"""

from __future__ import annotations

import os

from flask import Flask, jsonify, request

from brain import CoreBrain


app = Flask(__name__)
brain = CoreBrain(interactive_confirm=False)


@app.after_request
def add_cors_headers(response):
    """Allow local frontend to call this API from another port."""
    response.headers["Access-Control-Allow-Origin"] = "*"
    response.headers["Access-Control-Allow-Headers"] = "Content-Type"
    response.headers["Access-Control-Allow-Methods"] = "POST, OPTIONS"
    return response


@app.get("/")
def root() -> tuple[object, int]:
    return jsonify({"status": "ok", "service": "HOHO CORE API"}), 200


@app.get("/health")
def health() -> tuple[object, int]:
    return jsonify({"status": "ok"}), 200


@app.route("/command", methods=["POST", "OPTIONS"])
def command() -> tuple[object, int]:
    if request.method == "OPTIONS":
        return jsonify({"ok": True}), 200

    payload = request.get_json(silent=True) or {}
    raw_command = str(payload.get("command", "")).strip()

    if not raw_command:
        return jsonify({"response": "No command provided."}), 400

    normalized = raw_command.strip()
    if not normalized.lower().startswith("core"):
        # Voice UX: allow natural commands and enforce wake-word internally.
        normalized = f"core {normalized}"

    result = brain.process_input(normalized)
    response_text = result.response.strip() if result.response else ""
    if not response_text:
        response_text = "Say your command starting with core."

    return jsonify({"response": response_text}), 200


if __name__ == "__main__":
    api_port = int(os.getenv("CORE_API_PORT", "5050"))
    app.run(host="127.0.0.1", port=api_port, debug=False)
