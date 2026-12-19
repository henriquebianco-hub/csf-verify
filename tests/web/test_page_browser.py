"""The browser page end to end in Chromium: Pyodide loads from its site, the checks run in the
tab, and the reports show and download. Needs internet access (for Pyodide only)."""

from __future__ import annotations

import json
import threading
from collections.abc import Iterator
from pathlib import Path
from typing import Any

import pytest
from playwright.sync_api import Browser, Page, expect

from csf_verify.web import build_site, worker_csp
from csf_verify.web.server import serve
from tests.conftest import EXAMPLE

pytestmark = pytest.mark.browser
LOAD = 180_000  # first load downloads Pyodide (about 15 MB)


@pytest.fixture(scope="module")
def url(tmp_path_factory: pytest.TempPathFactory) -> Iterator[str]:
    site = build_site(tmp_path_factory.mktemp("site"))
    httpd = serve(site, 8840, worker_csp=worker_csp())
    threading.Thread(target=httpd.serve_forever, daemon=True).start()
    yield f"http://127.0.0.1:{httpd.server_address[1]}/"
    httpd.shutdown()
    httpd.server_close()


@pytest.fixture
def requests() -> list[Any]:
    return []


@pytest.fixture
def page(browser: Browser, url: str, requests: list[Any]) -> Iterator[Page]:
    context = browser.new_context(accept_downloads=True)
    context.on("request", lambda r: requests.append(r))
    p = context.new_page()
    p.goto(url)
    expect(p.locator("#status")).to_have_text(
        "Ready. Your files stay in this browser tab.", timeout=LOAD
    )
    yield p
    context.close()


def test_example_runs_and_its_report_shows(page: Page) -> None:
    page.check("input[value=uc1]")
    page.click("#example")
    # The example's files go into the ordinary pickers; the user runs them like any other files.
    expect(page.locator("#status")).to_contain_text("analysis-uc1.docx")
    names = page.eval_on_selector("#sources", "el => [...el.files].map(f => f.name)")
    assert names == ["information-security-policy.md", "device-lifecycle-standard.md",
                     "risk-register.csv"]  # fmt: skip
    expect(page.locator("#run")).to_be_focused()
    page.click("#run")
    expect(page.locator("#summary")).to_contain_text("analysis-uc1.docx: 13 findings")
    expect(page.locator("#results-h")).to_be_focused()
    # The results take the page's Report tab, with the report filling it ...
    expect(page.get_by_role("tab", name="Report")).to_have_attribute("aria-selected", "true")
    expect(page.locator("#form")).to_be_hidden()
    frame = page.frame_locator("#report")
    expect(frame.locator("h1")).to_be_visible()
    expect(frame.locator("#findings-table tbody tr").first).to_be_visible()
    page.get_by_role("tab", name="Check an analysis").click()
    expect(page.locator("#form")).to_be_visible()
    expect(page.locator("#report")).to_be_hidden()
    page.get_by_role("tab", name="Report").click()
    # ... and opens in a browser tab of its own, which prints like any page.
    with page.expect_popup() as popup:
        page.get_by_role("link", name="Open in a new tab to print").click()
    report_tab = popup.value
    expect(report_tab.locator("h1")).to_be_visible()
    expect(report_tab.locator("#findings-table tbody tr").first).to_be_visible()
    report_tab.close()
    for link, name in (("Findings (JSON)", "findings.json"), ("Report (HTML)", "report.html")):
        with page.expect_download() as info:
            page.get_by_role("link", name=f"Download {link}").click()
        assert info.value.suggested_filename == name
        data = Path(info.value.path()).read_bytes()
        expected = (EXAMPLE / "uc1" / "expected" / name).read_bytes()
        assert data == expected, f"{name} from the browser differs from the command line's"
    # The redacted bug report: offered after a run, with no text from the files.
    expect(page.locator("#bug")).to_be_visible()
    with page.expect_download() as info:
        page.get_by_role("link", name="Download a bug report").click()
    assert info.value.suggested_filename == "bug-report.json"
    report = json.loads(Path(info.value.path()).read_text("utf-8"))
    assert report["run"]["use_case"] == "uc1" and report["tool"]["platform"] == "Emscripten"
    assert "Larkspur" not in json.dumps(report)


def test_chosen_files_are_checked_and_never_sent(page: Page, requests: list[Any]) -> None:
    """PRIVACY.md: the browser page does not upload your files; every request it makes goes to
    your computer or Pyodide's site, and is a download (GET)."""
    page.check("input[value=uc2]")
    page.set_input_files("#analysis", EXAMPLE / "analysis-uc2.xlsx")
    page.set_input_files("#sources", sorted((EXAMPLE / "sources").iterdir()))
    page.set_input_files("#register", EXAMPLE / "register.csv")
    page.set_input_files("#risk_register", EXAMPLE / "sources" / "risk-register.csv")
    page.set_input_files("#records", EXAMPLE / "inventory.csv")
    page.set_input_files("#org_config", EXAMPLE / "csf-verify.org.yaml")
    page.click("#run")
    expect(page.locator("#summary")).to_contain_text("analysis-uc2.xlsx: 32 findings")
    expect(page.get_by_role("link", name="Download annotated workbook")).to_be_visible()
    hosts = {r.url.split("/")[2] for r in requests if r.url.startswith("http")}
    assert hosts <= {page.url.split("/")[2], "cdn.jsdelivr.net"}, hosts
    assert all(r.method == "GET" for r in requests), [r.url for r in requests if r.method != "GET"]


def test_missing_analysis_and_bad_input_are_explained(page: Page) -> None:
    page.click("#run")
    expect(page.locator("#status")).to_have_text("Choose the AI-generated analysis to check.")
    expect(page.locator("#analysis")).to_be_focused()
    page.set_input_files(
        "#analysis",
        files=[
            {
                "name": "analysis.xlsx",
                "mimeType": "application/octet-stream",
                "buffer": b"not a workbook",
            }
        ],
    )
    page.click("#run")
    expect(page.locator("#status")).to_contain_text("csf-verify could not check this")
    expect(page.locator("#run")).to_be_enabled()
    expect(page.get_by_role("link", name="Download a bug report")).to_be_visible()


def test_fields_follow_the_use_case(page: Page) -> None:
    expect(page.locator("#register")).to_be_visible()
    expect(page.locator("#community_profile")).to_be_hidden()
    page.check("input[value=uc3]")
    expect(page.locator("#community_profile")).to_be_visible()
    expect(page.locator("#register")).to_be_hidden()
    page.check("input[value=uc1]")
    expect(page.locator("#register")).to_be_hidden()
    expect(page.locator("#records")).to_be_hidden()
    expect(page.locator("#sources")).to_be_visible()


def test_identifiers_only_hides_the_other_inputs_and_runs(page: Page, tmp_path: Path) -> None:
    page.check("input[value=ids]")
    for hidden in (
        "#sources",
        "#register",
        "#records",
        "#org_config",
        "#prompt_variant",
        "#example",
    ):
        expect(page.locator(hidden)).to_be_hidden()
    plan = tmp_path / "plan.md"
    plan.write_text(
        "# Plan\n\nGV.OC-01 is done; PR.AC-1 and GV.XX-01 are next.\n", encoding="utf-8"
    )
    page.set_input_files("#analysis", plan)
    expect(page.locator("#ready")).to_have_text("Ready to check the CSF identifiers in plan.md.")
    page.click("#run")
    expect(page.locator("#summary")).to_contain_text("plan.md: 2 findings")
    with page.expect_popup() as popup:
        page.click("#open-report")
    expect(popup.value.locator("body")).to_contain_text("CSF identifiers only")


def test_check_another_analysis_starts_over(page: Page) -> None:
    page.click("#example")
    expect(page.locator("#status")).to_contain_text("Run the checks")
    page.click("#run")
    expect(page.locator("#summary")).to_contain_text("findings")
    page.get_by_role("button", name="Check another analysis").click()
    expect(page.locator("#results")).to_be_hidden()
    expect(page.locator("#form")).to_be_visible()
    expect(page.get_by_role("tab", name="Report")).to_be_disabled()
    expect(page.locator("#bug")).to_be_hidden()
    expect(page.locator("#status")).to_have_text(
        "Ready for another analysis. Pick its use case, then add its files."
    )
    expect(page.locator("#analysis-chosen li")).to_have_count(0)
    expect(page.locator("input[value=uc2]")).to_be_focused()
    page.click("#example")
    expect(page.locator("#status")).to_contain_text("Run the checks")
    page.click("#run")
    expect(page.locator("#summary")).to_contain_text("analysis-uc2.xlsx: ")


def test_chosen_files_are_listed_and_can_be_taken_out(page: Page) -> None:
    expect(page.locator("#ready")).to_contain_text("Add the AI-generated analysis")
    page.set_input_files("#analysis", EXAMPLE / "analysis-uc2.xlsx")
    page.set_input_files("#records", [EXAMPLE / "inventory.csv", EXAMPLE / "register.csv"])
    expect(page.locator("#ready")).to_have_text(
        "Ready to check analysis-uc2.xlsx with 2 more files."
    )
    page.get_by_role("button", name="Remove register.csv").click()
    names = page.eval_on_selector("#records", "el => [...el.files].map(f => f.name)")
    assert names == ["inventory.csv"]
    page.click("#clear")
    expect(page.locator("#analysis-chosen li")).to_have_count(0)
    expect(page.locator("#ready")).to_contain_text("Add the AI-generated analysis")


def test_accessibility_scan(browser: Browser, url: str) -> None:
    """axe-core finds no WCAG 2.1 A/AA violations on the form and the results."""
    from axe_playwright_python.sync_playwright import Axe

    context = browser.new_context(bypass_csp=True)  # axe is injected as a script
    p = context.new_page()
    p.goto(url)
    expect(p.locator("#status")).to_contain_text("Ready", timeout=LOAD)
    options = {"runOnly": {"type": "tag", "values": ["wcag2a", "wcag2aa", "wcag21a", "wcag21aa"]}}
    results = Axe().run(p, options=options)
    assert results.violations_count == 0, results.generate_report()
    p.click("#example")
    expect(p.locator("#status")).to_contain_text("Run the checks")
    p.click("#run")
    expect(p.locator("#summary")).to_contain_text("findings")
    results = Axe().run(p, options=options)
    assert results.violations_count == 0, results.generate_report()
    p.emulate_media(color_scheme="dark")
    results = Axe().run(p, options=options)
    assert results.violations_count == 0, results.generate_report()
    context.close()
