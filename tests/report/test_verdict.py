"""The result line at the top of report.html and report.md: errors, warnings only, or clean.
Only baseline and extension findings decide it (as they decide the exit status), and it never
uses compliance wording (R13)."""

from __future__ import annotations

import re

from csf_verify.core import load_core
from csf_verify.models import FindingsReport
from csf_verify.report.html import render_html
from csf_verify.report.json import from_json
from csf_verify.report.markdown import render_markdown
from csf_verify.report.view import rows_with_error, verdict
from tests.conftest import EXAMPLE


def _example() -> FindingsReport:
    return from_json((EXAMPLE / "expected" / "findings.json").read_text(encoding="utf-8"))


def _only(report: FindingsReport, severities: set[str], layer: str | None = None) -> FindingsReport:
    kept = [
        f.model_copy(update={"layer": layer}) if layer else f
        for f in report.findings
        if f.severity in severities
    ]
    return report.model_copy(update={"findings": kept})


def test_errors_say_not_to_rely_on_the_analysis_yet() -> None:
    report = _example()
    errors = sum(1 for f in report.findings if f.severity == "error")
    v = verdict(report)
    assert v.kind == "error"
    assert v.headline == f"Do not rely on this analysis yet: {errors} errors to resolve."
    assert f"{rows_with_error(report)} of {report.run.analysis.rows_checked} rows" in v.details[0]


def test_warnings_only() -> None:
    v = verdict(_only(_example(), {"warning"}))
    assert v.kind == "warning" and v.headline.startswith("No errors. ")


def test_clean_run_is_not_a_compliance_statement() -> None:
    v = verdict(_only(_example(), set()))
    assert v.kind == "clean"
    assert "not a compliance determination" in " ".join(v.details)


def test_ai_advisory_errors_do_not_decide_the_result() -> None:
    report = _only(_example(), {"error"}, layer="ai-advisory")
    report = report.model_copy(
        update={
            "summary": report.summary.model_copy(
                update={"by_layer": {"baseline": 0, "extension": 0, "ai-advisory": 1}}
            )
        }
    )
    v = verdict(report)
    assert v.kind == "clean"
    assert "1 AI-assisted finding is advisory and does not change this result." in v.details
    assert rows_with_error(report) == 0


def test_result_is_first_in_both_reports_and_avoids_compliance_wording() -> None:
    report = _example()
    core = load_core()
    html = render_html(report, core)
    md = render_markdown(report, core)
    headline = verdict(report).headline
    assert html.index('id="verdict"') < html.index('id="summary"') < html.index('id="run"')
    assert html.index('id="details"') < html.index('id="run"')
    assert headline in html and f"**{headline}**" in md
    for text in (html, md):
        assert not re.search(r"\b(non-)?compliant\b", text, re.IGNORECASE)


def test_charts_have_a_table_view() -> None:
    html = render_html(_example(), load_core())
    assert html.count('<details class="as-table">') == 2
    assert "<summary>View as table</summary>" in html


def test_manual_dark_theme_matches_the_system_dark_theme() -> None:
    css = (EXAMPLE.parents[1] / "src" / "csf_verify" / "report" / "html" / "report.css").read_text(
        encoding="utf-8"
    )
    system = css.split("prefers-color-scheme: dark)")[1].split("}")[0]
    manual = css.split(':root[data-theme="dark"] {')[1].split("}")[0]
    pairs = lambda block: set(re.findall(r"(--[\w-]+):\s*([^;]+);", block))  # noqa: E731
    assert pairs(system) and pairs(system) == pairs(manual)
