"""A stand-in model server on 127.0.0.1 for tests: OpenAI-compatible and Anthropic shapes.

It never calls a real model. Its verdict depends only on the request text, so tests are
repeatable: a citation of an interview gets ``partially_supports``, a passage that is a whole
markdown section gets ``does_not_support``, anything else ``supports``.
"""

from __future__ import annotations

import http.server
import json
import threading
from collections.abc import Iterator
from contextlib import contextmanager
from dataclasses import dataclass, field
from typing import Any


def stub_verdict(user_text: str) -> str:
    if "Citation being checked: INT-" in user_text:
        return "partially_supports"
    if "\n## " in user_text.split("Cited passage", 1)[-1]:
        return "does_not_support"
    return "supports"


@dataclass
class Stub:
    url: str
    requests: list[dict[str, Any]] = field(default_factory=list)
    headers: list[dict[str, str]] = field(default_factory=list)
    status: list[int] = field(default_factory=list)  # statuses to answer with first
    reply: str | None = None  # raw text to answer with instead of the JSON verdict
    finish: str = "stop"


@contextmanager
def stub_server() -> Iterator[Stub]:
    state = Stub(url="")

    class Handler(http.server.BaseHTTPRequestHandler):
        def do_POST(self) -> None:
            body = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
            state.requests.append(body)
            state.headers.append({k.lower(): v for k, v in self.headers.items()})
            if state.status:
                code = state.status.pop(0)
                self.send_response(code)
                self.end_headers()
                self.wfile.write(b'{"error": "stub"}')
                return
            user = body["messages"][-1]["content"]
            text = (
                state.reply
                if state.reply is not None
                else json.dumps({"verdict": stub_verdict(user), "rationale": "Stub answer."})
            )
            if self.path.endswith("/chat/completions"):
                choice = {
                    "message": {"role": "assistant", "content": text},
                    "finish_reason": state.finish,
                }
                out = {"choices": [choice]}
            else:
                out = {"content": [{"type": "text", "text": text}], "stop_reason": "end_turn"}
            data = json.dumps(out).encode()
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(data)))
            self.end_headers()
            self.wfile.write(data)

        def log_message(self, format: str, *args: Any) -> None:
            pass

    httpd = http.server.ThreadingHTTPServer(("127.0.0.1", 0), Handler)
    threading.Thread(target=httpd.serve_forever, daemon=True).start()
    state.url = f"http://127.0.0.1:{httpd.server_address[1]}/v1"
    try:
        yield state
    finally:
        httpd.shutdown()
        httpd.server_close()
