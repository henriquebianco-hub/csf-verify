"""R14 (5,000 findings: opens within 2 seconds and stays responsive) and R15 (a dark theme that
follows the system setting and still meets R10). Browser tests run with: -m browser."""

from __future__ import annotations

import re
from collections.abc import Iterator
from pathlib import Path
from typing import Any

import pytest

from csf_verify.core import load_core
from csf_verify.engine import RunInputs, run
from csf_verify.examples import demo_inputs
from csf_verify.models import Counts, Location
from csf_verify.report.html import render_html
from csf_verify.report.html.charts import FILL
from tests.conftest import EXAMPLE

CSS = (Path(__file__).resolve().parents[2] / "src/csf_verify/report/html/report.css").read_text(
    "utf-8"
)
REPORTS = [
    EXAMPLE / "expected" / "report.html",
    EXAMPLE / "uc3" / "expected" / "report.html",
    EXAMPLE / "clean" / "expected-uc2" / "report.html",
    EXAMPLE / "uc1" / "expected" / "report.html",
]


# --- R15 contrast, computed from the stylesheet (no browser needed) ------------------------


def _vars(block: str) -> dict[str, str]:
    return dict(re.findall(r"--([a-z-]+):\s*(#[0-9a-fA-F]{6})", block))


def _luminance(hex_color: str) -> float:
    def channel(c: int) -> float:
        v = c / 255
        return v / 12.92 if v <= 0.03928 else ((v + 0.055) / 1.055) ** 2.4

    r, g, b = (int(hex_color[i : i + 2], 16) for i in (1, 3, 5))
    return 0.2126 * channel(r) + 0.7152 * channel(g) + 0.0722 * channel(b)


def contrast(a: str, b: str) -> float:
    hi, lo = sorted((_luminance(a), _luminance(b)), reverse=True)
    return (hi + 0.05) / (lo + 0.05)


LIGHT = _vars(CSS.split("@media screen and (prefers-color-scheme: dark)")[0])
DARK = {
    **LIGHT,
    **_vars(CSS.split("@media screen and (prefers-color-scheme: dark)")[1].split("}")[0]),
}


@pytest.mark.parametrize("theme", [LIGHT, DARK], ids=["light", "dark"])
def test_theme_colors_meet_wcag_aa(theme: dict[str, str]) -> None:
    pairs = [
        ("ink", "bg"),
        ("muted", "bg"),
        ("link", "bg"),
        ("ink", "panel"),
        ("muted", "panel"),
        ("ink", "error-tint"),
        ("ink", "warning-tint"),
        ("ink", "info-tint"),
        ("ink", "fill-none"),
        ("ink", "fill-missing"),
    ]
    for fg, bg in pairs:
        assert contrast(theme[fg], theme[bg]) >= 4.5, (fg, bg, theme[fg], theme[bg])
    for sev in ("error", "warning", "info"):  # badges and chart fills carry dark text
        assert contrast("#1a1a1a", FILL[sev]) >= 4.5, sev
    assert contrast(theme["focus"], theme["bg"]) >= 3  # non-text contrast for the focus ring


def test_dark_theme_is_declared() -> None:
    assert DARK["bg"] != LIGHT["bg"]
    for path in REPORTS:
        html = path.read_text(encoding="utf-8")
        assert '<meta name="color-scheme" content="light dark">' in html
        assert "prefers-color-scheme: dark" in html


# --- Browser tests ---------------------------------------------------------------------------


def _big_report_html(n: int = 5000) -> str:
    report = run(demo_inputs()).report
    base = [f for f in report.findings if f.location.outcome_id and f.location.row]
    findings = []
    for i in range(n):
        f = base[i % len(base)]
        loc = Location(
            sheet=f.location.sheet,
            row=2 + i,
            column=f.location.column,
            outcome_id=f.location.outcome_id,
        )
        findings.append(f.model_copy(update={"id": f"{i:012x}", "location": loc}))
    sev = {s: sum(1 for f in findings if f.severity == s) for s in ("error", "warning", "info")}
    summary = Counts(
        by_severity=sev,
        by_layer={"baseline": n, "extension": 0, "ai-advisory": 0},
        total=n,
    )
    big = report.model_copy(update={"findings": findings, "summary": summary})
    return render_html(big, load_core())


@pytest.fixture(scope="module")
def big_report(tmp_path_factory: pytest.TempPathFactory) -> Path:
    path = tmp_path_factory.mktemp("big") / "report.html"
    path.write_text(_big_report_html(), encoding="utf-8")
    return path


def _page(browser: Any, url: str, **kwargs: Any) -> Iterator[Any]:
    context = browser.new_context(**kwargs)
    context.route(
        "**/*",
        lambda route: (
            route.continue_() if route.request.url.split("#")[0] == url else route.abort()
        ),
    )
    page = context.new_page()
    errors: list[str] = []
    page.on("pageerror", lambda e: errors.append(str(e)))
    yield page
    assert errors == [], errors
    context.close()


@pytest.mark.browser
def test_5000_findings_open_within_two_seconds_and_stay_responsive(
    browser: Any, big_report: Path
) -> None:
    """R14."""
    url = big_report.as_uri()
    for page in _page(browser, url):
        page.goto(url, wait_until="load")
        load_ms = page.evaluate("() => performance.getEntriesByType('navigation')[0].loadEventEnd")
        assert load_ms < 2000, f"opened in {load_ms:.0f} ms"
        assert page.locator("#findings-table tbody tr").count() == 5000
        filter_ms = page.evaluate(
            """() => {
                const s = document.getElementById('f-severity');
                const t = performance.now();
                s.value = 'warning';
                s.dispatchEvent(new Event('change'));
                return performance.now() - t;
            }"""
        )
        assert filter_ms < 300, f"filter took {filter_ms:.0f} ms"
        search_ms = page.evaluate(
            """() => new Promise(resolve => {
                const q = document.getElementById('f-search');
                const count = document.getElementById('count');
                const before = count.textContent;
                const t = performance.now();
                q.value = 'zzz-no-match';
                q.dispatchEvent(new Event('input'));
                const poll = () => count.textContent !== before
                    ? resolve(performance.now() - t) : setTimeout(poll, 5);
                poll();
            })"""
        )
        assert search_ms < 1000, f"search took {search_ms:.0f} ms"
        sort_ms = page.evaluate(
            """() => {
                const b = document.querySelector('#findings-table thead th:nth-child(6) button');
                const t = performance.now();
                b.click();
                return performance.now() - t;
            }"""
        )
        assert sort_ms < 1000, f"sort took {sort_ms:.0f} ms"


def _not_run_report(folder: Path) -> Path:
    """The UC2 example checked with the analysis alone, so the 'Checks not run' box shows."""
    inputs = RunInputs(analysis=demo_inputs().analysis)
    report = run(inputs).report
    assert report.run.not_run
    path = folder / "report.html"
    path.write_text(render_html(report, load_core()), encoding="utf-8")
    return path


@pytest.mark.browser
@pytest.mark.parametrize("which", [*REPORTS, None], ids=["uc2", "uc3", "clean", "uc1", "not-run"])
def test_dark_theme_follows_the_system_and_passes_the_scan(
    browser: Any, which: Path | None, tmp_path: Path
) -> None:
    """R15: dark when the system is dark, light otherwise, and axe finds no AA violations."""
    from axe_playwright_python.sync_playwright import Axe

    path = which if which is not None else _not_run_report(tmp_path)
    url = path.resolve().as_uri()
    options = {"runOnly": {"type": "tag", "values": ["wcag2a", "wcag2aa", "wcag21a", "wcag21aa"]}}
    for scheme, expected in (("dark", "rgb(22, 22, 22)"), ("light", "rgb(255, 255, 255)")):
        for page in _page(browser, url, color_scheme=scheme):
            page.goto(url)
            bg = page.evaluate("() => getComputedStyle(document.body).backgroundColor")
            assert bg == expected, (scheme, bg)
            text = page.evaluate(
                "() => getComputedStyle(document.querySelector('.chart .ink')).fill"
            )
            assert text == ("rgb(236, 236, 236)" if scheme == "dark" else "rgb(26, 26, 26)")
            results = Axe().run(page, options=options)
            assert results.violations_count == 0, results.generate_report()
