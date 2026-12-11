"""A small JSON-over-HTTPS client on the standard library (no provider SDK, no extra package)."""

from __future__ import annotations

import json
import time
import urllib.error
import urllib.request
from typing import Any

from csf_verify.ai.judge import JudgeError

RETRY_STATUS = {408, 409, 429, 500, 502, 503, 504, 529}


def post_json(
    url: str,
    body: dict[str, Any],
    headers: dict[str, str],
    timeout: float,
    attempts: int = 3,
    what: str = "the AI endpoint",
) -> dict[str, Any]:
    data = json.dumps(body).encode("utf-8")
    request_headers = {"Content-Type": "application/json", **headers}
    for attempt in range(attempts):
        request = urllib.request.Request(url, data=data, headers=request_headers, method="POST")
        try:
            with urllib.request.urlopen(request, timeout=timeout) as response:
                parsed: dict[str, Any] = json.loads(response.read().decode("utf-8"))
                return parsed
        except urllib.error.HTTPError as exc:
            detail = exc.read().decode("utf-8", "replace")[:300]
            if exc.code in RETRY_STATUS and attempt < attempts - 1:
                time.sleep(2**attempt)
                continue
            if exc.code in (401, 403):
                raise JudgeError(
                    f"{what} refused the API key (HTTP {exc.code}). Check the key in your "
                    "environment."
                ) from None
            if exc.code == 404:
                raise JudgeError(
                    f"{what} answered 404: check the endpoint and the model name. {detail}"
                ) from None
            raise JudgeError(f"{what} returned HTTP {exc.code}: {detail}") from None
        except (urllib.error.URLError, TimeoutError, ConnectionError) as exc:
            if attempt < attempts - 1:
                time.sleep(2**attempt)
                continue
            reason = getattr(exc, "reason", exc)
            raise JudgeError(f"Could not reach {what} at {url}: {reason}") from None
    raise JudgeError(f"Could not reach {what} at {url}")
