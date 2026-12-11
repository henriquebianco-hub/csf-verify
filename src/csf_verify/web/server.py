"""A small web server for the browser page, reachable from this computer only."""

from __future__ import annotations

import errno
import functools
import http.server
import os
from pathlib import Path
from typing import Any

TYPES = {
    ".wasm": "application/wasm",
    ".mjs": "text/javascript",
    ".js": "text/javascript",
    ".zip": "application/zip",
    ".json": "application/json",
    ".whl": "application/zip",
}


class Handler(http.server.SimpleHTTPRequestHandler):
    """Serves the page; ``/pyodide/...`` comes from a local Pyodide release when given."""

    pyodide_dir: Path | None = None
    worker_csp = ""

    def guess_type(self, path: str | os.PathLike[str]) -> str:
        return TYPES.get(Path(path).suffix.lower()) or super().guess_type(path)

    def translate_path(self, path: str) -> str:
        clean = path.split("?", 1)[0].split("#", 1)[0]
        if self.pyodide_dir is not None and clean.startswith("/pyodide/"):
            rel = Path(clean.removeprefix("/pyodide/"))
            target = (self.pyodide_dir / rel).resolve()
            if self.pyodide_dir.resolve() in target.parents:
                return str(target)
            return str(self.pyodide_dir / "__missing__")
        return super().translate_path(path)

    def end_headers(self) -> None:
        self.send_header("Cache-Control", "no-store")
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("Referrer-Policy", "no-referrer")
        if self.path.split("?", 1)[0] == "/worker.js" and self.worker_csp:
            self.send_header("Content-Security-Policy", self.worker_csp)
        super().end_headers()

    def log_message(self, format: str, *args: Any) -> None:  # keep the terminal quiet
        pass


class _Server(http.server.ThreadingHTTPServer):
    # On Windows, SO_REUSEADDR lets a second server bind a port that is already in use, so the
    # page could open on another program's port. Elsewhere it only skips TIME_WAIT.
    allow_reuse_address = os.name != "nt"


# A taken port: EADDRINUSE; on Windows also WSAEADDRINUSE and WSAEACCES (exclusive use).
_PORT_TAKEN = {errno.EADDRINUSE, 10048, 10013}


def serve(
    site: Path, port: int, pyodide_dir: Path | None = None, worker_csp: str = ""
) -> http.server.HTTPServer:
    """Bind to 127.0.0.1 on ``port`` or the next free port (up to 20 tries)."""
    attrs = {"pyodide_dir": pyodide_dir, "worker_csp": worker_csp}
    handler = type("SiteHandler", (Handler,), attrs)
    factory = functools.partial(handler, directory=os.fspath(site))
    for candidate in range(port, port + 20):
        try:
            return _Server(("127.0.0.1", candidate), factory)
        except OSError as exc:
            if exc.errno not in _PORT_TAKEN and getattr(exc, "winerror", None) not in _PORT_TAKEN:
                raise
    raise OSError(f"no free port between {port} and {port + 19}")
