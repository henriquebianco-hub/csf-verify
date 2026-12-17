"""Browser tests for report.html (R3-R7, R10, R11). Run with: uv run pytest tests/report -m browser

All network access is blocked; the report is opened from disk.
"""

from __future__ import annotations

import json
import re
from collections.abc import Iterator
from typing import Any

import pytest
from playwright.sync_api import Browser, Page, expect

from tests.conftest import EXAMPLE

pytestmark = pytest.mark.browser

REPORT = (EXAMPLE / "expected" / "report.html").resolve()
URL = REPORT.as_uri()
FINDINGS = json.loads((EXAMPLE / "expected" / "findings.json").read_text("utf-8"))["findings"]
TOTAL = len(FINDINGS)


def _block_network(context: Any, seen: list[str]) -> None:
    def handle(route: Any) -> None:
        seen.append(route.request.url)
        if route.request.url.startswith("file://") and route.request.url.split("#")[0] == URL:
            route.continue_()
        else:
            route.abort()

    context.route("**/*", handle)


@pytest.fixture
def report(browser: Browser) -> Iterator[Page]:
    context = browser.new_context()
    seen: list[str] = []
    _block_network(context, seen)
    page = context.new_page()
    errors: list[str] = []
    page.on("pageerror", lambda e: errors.append(str(e)))
    page.on("console", lambda m: errors.append(m.text) if m.type == "error" else None)
    page.goto(URL)
    yield page
    assert errors == [], errors
    context.close()


def test_no_network_requests(browser: Browser) -> None:
    """R3: opening the file makes no request beyond the file itself."""
    context = browser.new_context()
    seen: list[str] = []
    _block_network(context, seen)
    page = context.new_page()
    csp: list[str] = []
    page.on(
        "console", lambda m: csp.append(m.text) if "Content Security Policy" in m.text else None
    )
    page.goto(URL)
    page.click("#f-severity")
    page.select_option("#f-severity", "error")
    page.emulate_media(media="print")
    assert [u for u in seen if u.split("#")[0] != URL] == []
    assert csp == []
    context.close()


def test_readable_without_javascript(browser: Browser) -> None:
    """R4: summary, charts and the full findings list show with JavaScript off."""
    context = browser.new_context(java_script_enabled=False)
    page = context.new_page()
    page.goto(URL)
    expect(page.locator("#summary")).to_contain_text("rows checked")
    assert page.locator("#charts svg.chart").count() == 3
    rows = page.locator("#findings-table tbody tr")
    assert rows.count() == TOTAL
    for i in range(TOTAL):
        expect(rows.nth(i)).to_be_visible()
    expect(page.locator("article.finding").first).to_be_visible()
    expect(page.locator("#controls")).to_be_hidden()
    expect(page.locator("#count")).to_have_text(f"{TOTAL} findings")
    context.close()


def _visible_rows(page: Page) -> list[dict[str, str]]:
    return page.eval_on_selector_all(
        "#findings-table tbody tr:not(.is-filtered)",
        "rows => rows.map(r => Object.assign({}, r.dataset))",
    )


def test_filters_search_and_count(report: Page) -> None:
    """R5: filter by Function, Category, severity, layer and rule; search; count always shown."""
    expect(report.locator("#controls")).to_be_visible()
    expect(report.locator("#count")).to_have_text(f"Showing all {TOTAL} findings")

    warnings = sum(1 for f in FINDINGS if f["severity"] == "warning")
    report.select_option("#f-severity", "warning")
    expect(report.locator("#count")).to_have_text(f"Showing {warnings} of {TOTAL} findings")
    assert {r["severity"] for r in _visible_rows(report)} == {"warning"}

    report.select_option("#f-function", "PR")
    assert all(r["function"] == "PR" and r["severity"] == "warning" for r in _visible_rows(report))

    report.click("#f-reset")
    expect(report.locator("#count")).to_have_text(f"Showing all {TOTAL} findings")

    report.select_option("#f-category", "ID.RA")
    assert {r["category"] for r in _visible_rows(report)} == {"ID.RA"}
    report.click("#f-reset")

    extension = sum(1 for f in FINDINGS if f["layer"] == "extension")
    assert extension == 1  # records-agree, labeled "Extension, not NIST guidance"
    report.select_option("#f-layer", "baseline")
    assert len(_visible_rows(report)) == TOTAL - extension
    report.select_option("#f-layer", "extension")
    expect(report.locator("#count")).to_have_text(f"Showing {extension} of {TOTAL} findings")
    assert {r["rule"] for r in _visible_rows(report)} == {"sp1353-ipd.uc2.records-agree"}
    report.click("#f-reset")

    report.select_option("#f-rule", "sp1353-ipd.uc2.row-set")
    assert {r["rule"] for r in _visible_rows(report)} == {"sp1353-ipd.uc2.row-set"}
    report.click("#f-reset")

    report.fill("#f-search", "int-legal")
    rows = _visible_rows(report)
    assert len(rows) == 1 and rows[0]["outcome"] == "GV.OC-03"
    # Filtering hides the matching details too.
    expect(report.locator("article.finding:not(.is-filtered)")).to_have_count(1)


def test_sort_any_column(report: Page) -> None:
    """R5: every column sorts; aria-sort reports the direction."""
    headers = report.locator("#findings-table thead th")
    for i in range(headers.count()):
        headers.nth(i).locator("button").click()
        expect(headers.nth(i)).to_have_attribute("aria-sort", "ascending")
    sev = headers.nth(3)
    sev.locator("button").click()  # first click sorts ascending (errors first)
    expect(sev).to_have_attribute("aria-sort", "ascending")
    first = report.locator("#findings-table tbody tr").first
    expect(first).to_have_attribute("data-severity", "error")
    sev.locator("button").click()
    expect(sev).to_have_attribute("aria-sort", "descending")
    expect(report.locator("#findings-table tbody tr").first).to_have_attribute(
        "data-severity", "warning"
    )


def test_chart_click_and_keyboard_filter_the_table(report: Page) -> None:
    """R5: chart bars and map cells filter the table, by mouse and by keyboard."""
    report.locator('.chart [data-filter-key="outcome"][data-filter-value="ID.RA-01"]').click()
    expect(report.locator("#f-outcome")).to_have_value("ID.RA-01")
    assert {r["outcome"] for r in _visible_rows(report)} == {"ID.RA-01"}

    bar = report.locator('.chart [data-filter-key="function"][data-filter-value="DE"]')
    expect(bar).to_have_attribute("role", "button")
    bar.focus()
    report.keyboard.press("Enter")
    expect(report.locator("#f-function")).to_have_value("DE")
    assert {r["function"] for r in _visible_rows(report)} == {"DE"}

    rule = report.locator('.chart [data-filter-key="rule"]').first
    rule.focus()
    report.keyboard.press(" ")
    assert len({r["rule"] for r in _visible_rows(report)}) == 1


def test_detail_view_and_stable_links(report: Page) -> None:
    """R6, R7: #finding-<id> opens the detail with location, cell text, outcome and rule source."""
    target = next(
        f for f in FINDINGS if f["location"].get("outcome_id") == "ID.RA-01" and f["evidence"]
    )
    report.select_option("#f-severity", "info")  # hides everything
    report.goto(f"{URL}#finding-{target['id']}")
    detail = report.locator(f"#finding-{target['id']}")
    expect(detail).to_be_visible()
    expect(detail).to_be_focused()
    for text in (
        "Location",
        "Cell text",
        "Outcome",
        target["rule_id"],
        target["rule_source"]["locator"],
        target["rule_source"]["quote"],
    ):
        expect(detail).to_contain_text(text)
    from csf_verify.core import load_core

    expect(detail).to_contain_text(load_core().by_id["ID.RA-01"].text)
    # Clicking the number in the table goes to the same anchor.
    report.click("#f-reset")
    report.locator(f'#findings-table a[href="#finding-{target["id"]}"]').click()
    assert report.url.endswith(f"#finding-{target['id']}")


def test_accessibility_scan(report: Page) -> None:
    """R10: axe-core finds no WCAG 2.1 A/AA violations, with JS on and after filtering."""
    from axe_playwright_python.sync_playwright import Axe

    axe = Axe()
    options = {"runOnly": {"type": "tag", "values": ["wcag2a", "wcag2aa", "wcag21a", "wcag21aa"]}}
    results = axe.run(report, options=options)
    assert results.violations_count == 0, results.generate_report()
    report.select_option("#f-severity", "error")
    results = axe.run(report, options=options)
    assert results.violations_count == 0, results.generate_report()


def test_keyboard_reaches_skip_link_and_controls(report: Page) -> None:
    """R10: everything works by keyboard."""
    report.keyboard.press("Tab")
    expect(report.locator("a.skip")).to_be_focused()
    report.keyboard.press("Enter")
    assert report.url.endswith("#findings")
    report.focus("#f-severity")
    report.keyboard.press("ArrowDown")
    assert report.locator("#f-severity").input_value() != ""


def test_severity_never_by_color_alone(report: Page) -> None:
    """R10: every severity badge carries a symbol and a word."""
    badges = report.locator("#findings-table .badge")
    for i in range(badges.count()):
        # Off-screen parts render only once scrolled to (R14); expect() waits for that frame.
        badges.nth(i).scroll_into_view_if_needed()
        expect(badges.nth(i)).to_have_text(re.compile(r"^\s*[✕!i] (Error|Warning|Info)\s*$"))


def test_print_shows_everything_without_controls(report: Page, tmp_path: Any) -> None:
    """R11: print media shows summary, charts and every finding with detail, not the controls."""
    report.select_option("#f-severity", "warning")  # a filter must not limit what prints
    report.emulate_media(media="print")
    expect(report.locator("#controls")).to_be_hidden()
    expect(report.locator("#summary")).to_be_visible()
    assert report.locator("#charts svg.chart").count() == 3
    rows = report.locator("#findings-table tbody tr")
    details = report.locator("article.finding")
    assert details.count() == TOTAL
    for i in range(TOTAL):
        expect(rows.nth(i)).to_be_visible()
        expect(details.nth(i)).to_be_visible()
    pdf = report.pdf(path=str(tmp_path / "report.pdf"))
    assert len(pdf) > 10_000


def test_theme_button_cycles_system_light_dark(report: Page) -> None:
    """The theme button overrides the system setting (R15 still applies to both themes)."""
    button = report.locator("#theme-toggle")
    expect(button).to_be_visible()
    expect(button).to_have_text("Theme: system")
    bg = "getComputedStyle(document.body).backgroundColor"
    report.emulate_media(color_scheme="light")
    button.click()
    expect(button).to_have_text("Theme: light")
    assert report.evaluate(bg) == "rgb(255, 255, 255)"
    button.click()
    expect(button).to_have_text("Theme: dark")
    assert report.evaluate(bg) == "rgb(22, 22, 22)"
    report.emulate_media(color_scheme="dark")
    button.click()
    expect(button).to_have_text("Theme: system")
    assert report.evaluate(bg) == "rgb(22, 22, 22)"
    report.emulate_media(color_scheme="light")
    assert report.evaluate(bg) == "rgb(255, 255, 255)"
