"""Reports name the Privacy Framework snapshot and show Privacy Framework outcomes (v1.3)."""

from __future__ import annotations

from csf_verify.core import load_catalog, load_core
from csf_verify.engine import run
from csf_verify.examples import demo_inputs
from csf_verify.report.html import render_html
from csf_verify.report.markdown import render_markdown
from csf_verify.report.view import build_view


def test_privacy_framework_findings_get_their_catalog_text_and_group() -> None:
    report = run(demo_inputs(use_case="uc3")).report
    pf = load_catalog("privacy-framework-1.0")
    assert [c.sha256 for c in report.run.catalogs] == [pf.sha256]
    view = build_view(report, load_core())
    by_oid = {v.f.location.outcome_id: v for v in view.findings}
    im_p2 = by_oid["ID.IM-P2"]
    assert im_p2.catalog == "Privacy Framework 1.0"
    assert im_p2.function == "Privacy Framework 1.0"
    element = pf.get("ID.IM-P2")
    assert element is not None and im_p2.outcome_text == element.text
    assert by_oid["PR.DS-P9"].outcome_text == ""
    assert ("Privacy Framework 1.0", "outcomes") in view.functions
    assert by_oid["GV.OC-04"].catalog == "CSF 2.0"


def test_reports_name_the_privacy_framework_snapshot() -> None:
    report = run(demo_inputs(use_case="uc3")).report
    sha = report.run.catalogs[0].sha256
    html = render_html(report, load_core())
    md = render_markdown(report, load_core())
    assert "Privacy Framework 1.0 Core" in html and sha in html
    assert "(not in the Privacy Framework 1.0 Core)" in html  # PR.DS-P9
    assert f"| Privacy Framework 1.0 Core | 1.0, SHA256 `{sha}` |" in md
