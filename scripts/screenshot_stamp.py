"""What the README and guide screenshots were taken from, so a test can tell when they are stale.

``scripts/make_screenshots.py`` writes ``docs/images/screenshots.json`` with the digest below.
``tests/regressions/test_release_metadata.py`` recomputes it: when the version, the browser page
or the example report changes and the images were not retaken, the test fails. The digest needs
no browser, so it runs everywhere the tests run.
"""

from __future__ import annotations

import hashlib
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
STAMP = ROOT / "docs" / "images" / "screenshots.json"

# Everything the images show. The example report carries the version, so a version bump
# also makes the images stale: app-check.png shows the version at the top of the page.
INPUTS = (
    "src/csf_verify/web/static/index.html",
    "src/csf_verify/web/static/app.css",
    "src/csf_verify/web/static/app.js",
    "examples/device-lifecycle/expected/report.html",
    "scripts/make_screenshots.py",
)


def current_version() -> str:
    text = (ROOT / "src" / "csf_verify" / "__init__.py").read_text("utf-8")
    match = re.search(r'^__version__ = "([^"]+)"', text, re.MULTILINE)
    if not match:
        raise ValueError("no __version__ in src/csf_verify/__init__.py")
    return match.group(1)


def digest() -> str:
    h = hashlib.sha256(current_version().encode())
    for rel in INPUTS:
        # Line endings are normalized so a checkout with CRLF gives the same digest.
        data = (ROOT / rel).read_bytes().replace(b"\r\n", b"\n")
        h.update(f"\0{rel}\0{len(data)}\0".encode())
        h.update(data)
    return h.hexdigest()


def write() -> None:
    stamp = {"version": current_version(), "inputs": list(INPUTS), "sha256": digest()}
    STAMP.write_text(json.dumps(stamp, indent=2) + "\n", encoding="utf-8")


def read() -> dict[str, object]:
    return json.loads(STAMP.read_text("utf-8"))
