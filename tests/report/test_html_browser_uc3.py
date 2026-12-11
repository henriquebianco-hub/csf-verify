"""Browser tests on the Use Case 3 example report: R1 to R13 still hold with UC3 rows (Function
and Category rows, a missing Category row). Run with: uv run pytest tests/report -m browser
"""

from __future__ import annotations

import json
from collections.abc import Iterator
from typing import Any

import pytest
from playwright.sync_api import Browser, Page, expect

from tests.conftest import EXAMPLE

pytestmark = pytest.mark.browser

EXPECTED = EXAMPLE / "uc3" / "expected"
URL = (EXPECTED / "report.html").resolve().as_uri()
FINDINGS = json.loads((EXPECTED / "findings.json").read_text("utf-8"))["findings"]
TOTAL = len(FINDINGS)


def _open(browser: Browser, seen: list[str], **kwargs: Any) -> tuple[Any, Page]:
    context = browser.new_context(**kwargs)

    def handle(route: Any) -> None:
        seen.append(route.request.url)
        if route.request.url.split("#")[0] == URL:
            route.continue_()
        else:
            route.abort()

    context.route("**/*", handle)
    page = context.new_page()
    page.goto(URL)
    return context, page


@pytest.fixture
def report(browser: Browser) -> Iterator[Page]:
    seen: list[str] = []
    context, page = _open(browser, seen)
    errors: list[str] = []
    page.on("pageerror", lambda e: errors.append(str(e)))
    yield page
    assert errors == [], errors
    assert [u for u in seen if u.split("#")[0] != URL] == []  # R3
    context.close()


def test_readable_without_javascript(browser: Browser) -> None:
    """R4."""
    context, page = _open(browser, [], java_script_enabled=False)
    assert page.locator("#charts svg.chart").count() == 3
    expect(page.locator("#findings-table tbody tr")).to_have_count(TOTAL)
    expect(page.locator("#count")).to_have_text(f"{TOTAL} findings")
    context.close()


def test_filters_reach_rollup_rows(report: Page) -> None:
    """R5: Function and Category rows filter like Subcategory rows."""
    report.select_option("#f-function", "DE")
    outcomes = report.eval_on_selector_all(
        "#findings-table tbody tr:not(.is-filtered)", "rows => rows.map(r => r.dataset.outcome)"
    )
    assert "DE" in outcomes and all(o.startswith("DE") for o in outcomes)
    report.click("#f-reset")
    report.select_option("#f-rule", "sp1353-ipd.uc3.mandatory-floor")
    expect(report.locator("#count")).to_have_text(f"Showing 1 of {TOTAL} findings")


def test_detail_link_for_a_category_row(report: Page) -> None:
    """R6, R7: a finding on a Category row has a working stable link."""
    target = next(f for f in FINDINGS if f["location"].get("outcome_id") == "RS.MA")
    report.goto(f"{URL}#finding-{target['id']}")
    detail = report.locator(f"#finding-{target['id']}")
    expect(detail).to_be_visible()
    expect(detail).to_contain_text(target["rule_source"]["quote"])


def test_accessibility_scan(report: Page) -> None:
    """R10."""
    from axe_playwright_python.sync_playwright import Axe

    options = {"runOnly": {"type": "tag", "values": ["wcag2a", "wcag2aa", "wcag21a", "wcag21aa"]}}
    results = Axe().run(report, options=options)
    assert results.violations_count == 0, results.generate_report()


def test_print_shows_every_finding(report: Page) -> None:
    """R11."""
    report.emulate_media(media="print")
    expect(report.locator("#controls")).to_be_hidden()
    details = report.locator("article.finding")
    assert details.count() == TOTAL
    for i in range(TOTAL):
        expect(details.nth(i)).to_be_visible()
