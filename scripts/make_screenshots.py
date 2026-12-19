"""Rewrite the README and guide screenshots from the example (examples/device-lifecycle).

    uv run python scripts/make_screenshots.py
    (CSFV_CHROMIUM=/path/to/chrome uses a local Chromium instead of Playwright's own)

Writes docs/images/report-light.png, report-dark.png and report-finding.png from the example
report, and app-check.png and app-report.png from the browser page as it opens and after
checking the Use Case 2 example, then docs/images/screenshots.json, which records what they
were taken from (a test fails when the version, the page or the example report has changed
since). Network access is blocked, as in the browser tests, so the
images show exactly what a reviewer sees.

The page is the one ``csf-verify ui`` builds. Only its worker is replaced, by one that answers
with the example's files and its expected outputs instead of loading Pyodide from the internet.
The browser tests check that the real page gives those outputs byte for byte, so the images match.
"""

from __future__ import annotations

import json
import os
import shutil
import tempfile
import threading
from pathlib import Path

from playwright.sync_api import Browser, expect, sync_playwright
from screenshot_stamp import write as write_stamp

ROOT = Path(__file__).resolve().parents[1]
REPORT = (ROOT / "examples" / "device-lifecycle" / "expected" / "report.html").resolve()
OUT = ROOT / "docs" / "images"
IMAGES = (
    "report-light.png",
    "report-dark.png",
    "report-finding.png",
    "app-check.png",
    "app-report.png",
)

# Stands in for worker.js: the same messages, answered from files in _shot/ (see app_site).
SHOT_WORKER = """
const get = async (p) => (await fetch("_shot/" + p)).arrayBuffer();
(async () => {
  const shot = await (await fetch("_shot/shot.json")).json();
  postMessage({ type: "ready", version: shot.version });
  onmessage = async (e) => {
    if (e.data.type === "example") {
      const files = await Promise.all(shot.example.map(async (f) => (
        { role: f.role, name: f.name, data: await get(f.path) })));
      postMessage({ type: "example-files", files }, files.map((f) => f.data));
    } else if (e.data.type === "run") {
      const files = await Promise.all(shot.outputs.map(async (o) => (
        { name: o.name, mime: o.mime, data: await get(o.path) })));
      postMessage({ type: "result", result: { ok: true, summary: shot.summary }, files,
        bug: { name: "bug-report.json", mime: "application/json", data: new Uint8Array(2) } });
    }
  };
})();
"""


def app_site(out: Path) -> Path:
    """The browser page, with SHOT_WORKER and the Use Case 2 example's inputs and outputs."""
    from csf_verify import __version__
    from csf_verify.browser import MIME
    from csf_verify.examples import browser_example
    from csf_verify.web import build_site

    site = build_site(out)
    shot = site / "_shot"
    example = []
    for i, f in enumerate(browser_example("uc2")):
        rel = f"in/{i}/{f['name']}"
        (shot / rel).parent.mkdir(parents=True)
        shutil.copyfile(f["path"], shot / rel)
        example.append({"role": f["role"], "name": f["name"], "path": rel})
    expected = ROOT / "examples" / "device-lifecycle" / "expected"
    names = ["report.html", "report.md", "findings.json", "findings.sarif"]
    names += sorted(p.name for p in expected.glob("*.xlsx"))
    outputs = []
    for name in names:
        shutil.copyfile(expected / name, shot / name)
        outputs.append({"name": name, "path": name, "mime": MIME[Path(name).suffix]})
    findings = json.loads((expected / "findings.json").read_text("utf-8"))
    summary = {
        "analysis": next(f["name"] for f in example if f["role"] == "analysis"),
        "total": findings["summary"]["total"],
        "by_severity": findings["summary"]["by_severity"],
        "not_run": len(findings["run"]["not_run"]),
    }
    data = {"version": __version__, "example": example, "outputs": outputs, "summary": summary}
    (shot / "shot.json").write_text(json.dumps(data), encoding="utf-8")
    (site / "worker.js").write_text(SHOT_WORKER, encoding="utf-8")
    return site


def app_shots(browser: Browser) -> None:
    """The page as it opens (the Check tab), and its Report tab after checking the example."""
    from csf_verify.web.server import serve

    with tempfile.TemporaryDirectory() as tmp:
        httpd = serve(app_site(Path(tmp) / "site"), 8870)
        threading.Thread(target=httpd.serve_forever, daemon=True).start()
        url = f"http://127.0.0.1:{httpd.server_address[1]}/"
        context = browser.new_context(
            viewport={"width": 1200, "height": 900}, device_scale_factor=1, color_scheme="light"
        )
        context.route(
            "**/*", lambda r: r.continue_() if r.request.url.startswith(url) else r.abort()
        )
        page = context.new_page()
        page.goto(url)
        expect(page.locator("#status")).to_contain_text("Ready")
        page.screenshot(path=str(OUT / "app-check.png"))
        page.click("#example")
        expect(page.locator("#status")).to_contain_text("Run the checks")
        page.click("#run")
        expect(page.locator("#summary")).to_contain_text("findings")
        expect(page.frame_locator("#report").locator("h1")).to_be_visible()
        page.evaluate("window.scrollTo(0, document.querySelector('.tabs').offsetTop - 16)")
        page.screenshot(path=str(OUT / "app-report.png"))
        context.close()
        httpd.shutdown()
        httpd.server_close()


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
        app_shots(browser)
        browser.close()
    for name in IMAGES:
        print(f"wrote {(OUT / name).relative_to(ROOT)}")
    write_stamp()
    print("wrote docs/images/screenshots.json")


if __name__ == "__main__":
    main()
