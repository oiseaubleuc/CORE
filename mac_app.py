"""
HOHO CORE macOS desktop app launcher.

This wraps the frontend in a native window using pywebview.
"""

from __future__ import annotations

import http.server
import socket
import socketserver
import threading
from pathlib import Path

import webview


ROOT_DIR = Path(__file__).resolve().parent
FRONTEND_DIR = ROOT_DIR / "frontend"


class SilentHttpRequestHandler(http.server.SimpleHTTPRequestHandler):
    """Static file handler with suppressed request logging."""

    def log_message(self, format: str, *args) -> None:  # noqa: A003
        return


def _find_free_port() -> int:
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
        sock.bind(("127.0.0.1", 0))
        return int(sock.getsockname()[1])


def start_static_server(port: int) -> socketserver.TCPServer:
    handler = lambda *args, **kwargs: SilentHttpRequestHandler(  # noqa: E731
        *args, directory=str(FRONTEND_DIR), **kwargs
    )
    httpd = socketserver.TCPServer(("127.0.0.1", port), handler)
    thread = threading.Thread(target=httpd.serve_forever, daemon=True)
    thread.start()
    return httpd


def main() -> None:
    if not FRONTEND_DIR.exists():
        raise FileNotFoundError("frontend directory not found.")

    port = _find_free_port()
    server = start_static_server(port)

    try:
        webview.create_window(
            title="HOHO CORE",
            url=f"http://127.0.0.1:{port}/index.html",
            width=1280,
            height=820,
            min_size=(900, 620),
            background_color="#000000",
            fullscreen=True,
        )
        webview.start()
    finally:
        server.shutdown()
        server.server_close()


if __name__ == "__main__":
    main()
