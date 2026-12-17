"""Rewrite the README screenshots from the example report (examples/device-lifecycle/expected).

    uv run python scripts/make_screenshots.py
    (CSFV_CHROMIUM=/path/to/chrome uses a local Chromium instead of Playwright's own)

Writes docs/images/report-light.png, report-dark.png and report-finding.png. Network access is
blocked, as in the browser tests, so the images show the report exactly as a reviewer opens it.
"""

from __future__ import annotations

import os
from pathlib import Path

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]
REPORT = (ROOT / "examples" / "device-lifecycle" / "expected" / "report.html").resolve()
OUT = ROOT / "docs" / "images"


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    url = REPORT.as_uri()
    with sync_playwright() as p:
        browser = p.chromium.launch(executable_path=os.environ.get("CSFV_CHROMIUM") or None)
        for scheme in ("light", "dark"):
            context = browser.new_context(
                viewport={"width": 1200, "height": 900},
                device_scale_factor=1,
                color_scheme=scheme,
            )
            context.route("**/*", lambda r: r.continue_() if r.request.url == url else r.abort())
            page = context.new_page()
            page.goto(url)
            page.screenshot(path=str(OUT / f"report-{scheme}.png"))
            if scheme == "light":
                first = page.locator("article.finding").first
                first.scroll_into_view_if_needed()
                first.screenshot(path=str(OUT / "report-finding.png"))
            context.close()
        browser.close()
    for name in ("report-light.png", "report-dark.png", "report-finding.png"):
        print(f"wrote {(OUT / name).relative_to(ROOT)}")


if __name__ == "__main__":
    main()
