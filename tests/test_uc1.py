"""Use Case 1 (Governance Review): reading Word and Markdown reports, the UC1 rules, and the
example with planted mistakes."""

from __future__ import annotations

import dataclasses
import io
import json
from pathlib import Path

import docx
import pytest
from typer.testing import CliRunner

from csf_verify.cli import FORMATS, app, write_reports
from csf_verify.engine import RunInputs, run
from csf_verify.examples import clean_example_inputs, demo_inputs
from csf_verify.loaders import InputFile
from csf_verify.loaders.document import DocumentError, load_document
from csf_verify.models import FindingsReport
from csf_verify.profiles import load_profile, resolve
from csf_verify.report.sarif import to_sarif
from tests.conftest import EXAMPLE

LAYOUT = load_profile("sp1353-ipd.uc1").layout
assert LAYOUT is not None
ORG = b"""
citations:
  patterns:
    section: '(?P<id>\\bPolicy)\\s*\\xc2\\xa7\\s*(?P<locator>[0-9.]*[0-9])'
    risk: '(?P<id>\\bR-[0-9]{2})\\b'
""".replace(b"\\xc2\\xa7", "§".encode())
SOURCES = [
    InputFile(
        "policy.md", b"# Policy\n\n## 1. Scope\n\n1.1 Applies to all.\n\n2.1 The CEO owns risk.\n"
    ),
    InputFile("risk-register.csv", b"id,title\nR-01,Old firmware\n"),
]
CATEGORIES = [
    ("GV.OC", "Organizational Context"),
    ("GV.RM", "Risk Management Strategy"),
    ("GV.RR", "Roles, Responsibilities, and Authorities"),
    ("GV.PO", "Policy"),
    ("GV.OV", "Oversight"),
    ("GV.SC", "Cybersecurity Supply Chain Risk Management"),
]


def report_md(
    statuses: dict[str, str] | None = None,
    evidence: dict[str, str] | None = None,
    order: list[str] | None = None,
    matrix: dict[str, str] | None = None,
    extra: str = "",
) -> str:
    statuses = {oid: "Partial" for oid, _ in CATEGORIES} | (statuses or {})
    evidence = evidence or {}
    names = dict(CATEGORIES)
    parts = [
        "# Governance review",
        "## 1. Scope and evidence base",
        "The axis is internal consistency across the artifacts. The review is non-prescriptive.",
        "## 2. Executive summary",
        "Intent is consistent; accountability is split.",
        "## 3. GV evaluation",
    ]
    for oid in order or [c for c, _ in CATEGORIES]:
        parts += [
            f"### {names.get(oid, 'Extra')} ({oid})",
            f"**Status:** {statuses.get(oid, 'Partial')}",
            evidence.get(oid, "Policy §2.1 names the CEO; Risk register R-01 disagrees."),
        ]
    parts += [
        "## 4. Governance breakdowns",
        "Policy vs. strategy, risk appetite, accountability, oversight and supply chain differ.",
        "## 5. Governance risk implications",
        "Decision authority, regulatory exposure, oversight and risk acceptance are affected.",
        extra,
        "## 6. Appendix: status matrix",
        "\n".join(
            [
                "| Category | Status | Basis |",
                "| --- | --- | --- |",
                *(
                    f"| {oid} | {(matrix or {}).get(oid, statuses[oid])} | basis |"
                    for oid, _ in CATEGORIES
                ),
            ]
        ),
        "\n".join(
            [
                "| Status | Meaning |",
                "| --- | --- |",
                "| Aligned | resolve consistently |",
                "| Partial | inconsistent |",
                "| Misaligned | conflicting |",
                "| Not addressed | absent |",
            ]
        ),
    ]
    return "\n\n".join(parts) + "\n"


def run_md(text: str, sources: list[InputFile] | None = SOURCES, variant: str = "full") -> set:
    result = run(
        RunInputs(
            analysis=InputFile("review.md", text.encode()),
            use_case="uc1",
            prompt_variant=variant,
            sources=sources,
            org_config=InputFile("org.yaml", ORG),
        )
    )
    return {(f.location.outcome_id, f.rule_id.rsplit(".", 1)[-1]) for f in result.report.findings}


# --- reading reports --------------------------------------------------------------------------


def test_a_well_formed_report_has_no_findings() -> None:
    assert run_md(report_md()) == set()


def test_markdown_rows_sections_and_matrix() -> None:
    a = load_document(InputFile("r.md", report_md().encode()), LAYOUT)
    assert a.format == "markdown"
    assert [r.outcome_id for r in a.rows] == [c for c, _ in CATEGORIES]
    assert a.rows[0].outcome_text == "Organizational Context"
    assert a.rows[0].cell("S") == "Partial"
    assert "Policy §2.1" in a.rows[0].cell("E")
    assert a.sheet == "3. GV evaluation"
    assert [r.outcome_id for r in a.matrix or []] == [c for c, _ in CATEGORIES]
    assert all(s.present for s in a.sections.values())
    lines = report_md().splitlines()
    assert lines[a.rows[0].row - 1].startswith("### Organizational Context")  # row is the line


def test_bold_lines_and_status_tables_work_as_headings() -> None:
    text = (
        "# Review\n\n## GV evaluation\n\n**GV.OC Organizational Context**\n\n"
        "| Status | Aligned |\n|---|---|\n\nPolicy §2.1.\n\nGV.RM — Risk Management Strategy\n\n"
        "Status – Misaligned\n\nSupporting evidence: Policy §1.1.\n"
    )
    a = load_document(InputFile("r.md", text.encode()), LAYOUT)
    assert [(r.outcome_id, r.cell("S"), r.cell("E")) for r in a.rows] == [
        ("GV.OC", "Aligned", "Policy §2.1."),
        ("GV.RM", "Misaligned", "Policy §1.1."),
    ]


def test_categories_are_found_without_an_evaluation_heading() -> None:
    text = "# Review\n\n## Organizational Context (GV.OC)\n\nStatus: Aligned\n\nPolicy §2.1.\n"
    a = load_document(InputFile("r.md", text.encode()), LAYOUT)
    assert [r.outcome_id for r in a.rows] == ["GV.OC"]
    assert not a.sections["evaluation"].present


def _docx(build) -> bytes:  # type: ignore[no-untyped-def]
    d = docx.Document()
    build(d)
    out = io.BytesIO()
    d.save(out)
    return out.getvalue()


def test_word_headings_bold_lines_and_tables() -> None:
    def build(d) -> None:  # type: ignore[no-untyped-def]
        d.add_heading("3. GV evaluation", level=1)
        p = d.add_paragraph()
        p.add_run("GV.OC — Organizational Context").bold = True
        d.add_paragraph("Status: Aligned")
        d.add_paragraph("Policy §2.1 agrees with Risk register R-01.")
        d.add_heading("Risk Management Strategy (GV.RM)", level=2)
        d.add_paragraph("Status: Partial")
        d.add_paragraph("Policy §1.1.")
        d.add_heading("6. Appendix: status matrix", level=1)
        t = d.add_table(rows=2, cols=3)
        for c, v in enumerate(["Category", "Status", "Basis"]):
            t.cell(0, c).text = v
        for c, v in enumerate(["GV.OC", "Aligned", "agree"]):
            t.cell(1, c).text = v

    a = load_document(InputFile("r.docx", _docx(build)), LAYOUT)
    assert a.format == "docx"
    assert [(r.outcome_id, r.cell("S")) for r in a.rows] == [
        ("GV.OC", "Aligned"),
        ("GV.RM", "Partial"),
    ]
    assert a.rows[0].cell("E") == "Policy §2.1 agrees with Risk register R-01."
    assert [(r.outcome_id, r.cell("S"), r.cell("E")) for r in a.matrix or []] == [
        ("GV.OC", "Aligned", "agree")
    ]


@pytest.mark.parametrize(
    ("name", "data", "message"),
    [
        ("r.pdf", b"%PDF", "unsupported report format"),
        ("r.docx", b"not a zip", "not a readable Word file"),
        ("r.md", b"\n\n", "the report is empty"),
    ],
)
def test_unreadable_reports_raise_a_clear_error(name: str, data: bytes, message: str) -> None:
    with pytest.raises(DocumentError, match=message):
        load_document(InputFile(name, data), LAYOUT)


def test_cli_explains_an_unreadable_report(tmp_path: Path) -> None:
    bad = tmp_path / "review.pdf"
    bad.write_bytes(b"%PDF")
    r = CliRunner().invoke(app, ["check", str(bad), "--use-case", "uc1", "--out", str(tmp_path)])
    assert r.exit_code == 2
    assert "unsupported report format" in r.output


# --- rules ------------------------------------------------------------------------------------


def test_status_vocabulary_and_presence() -> None:
    found = run_md(report_md(statuses={"GV.OC": "Largely aligned", "GV.RM": ""}))
    assert ("GV.OC", "status-vocabulary") in found
    assert ("GV.RM", "status-present") in found


def test_category_set_order_extra_and_missing() -> None:
    order = ["GV.OC", "GV.RR", "GV.RM", "GV.PO", "GV.OV", "ID.AM"]
    found = run_md(report_md(order=order))
    assert {f for f in found if f[1] == "category-set"} == {
        ("GV.RM", "category-set"),
        ("ID.AM", "category-set"),
        ("GV.SC", "category-set"),
    }


def test_citations_must_exist_in_the_sources() -> None:
    ev = {
        "GV.OC": "Policy §9.9 says so.",
        "GV.RM": "Risk register R-77 says so.",
        "GV.RR": "Handbook §1.1 says so.",
    }
    found = run_md(report_md(evidence=ev))
    assert ("GV.OC", "citations-exist") in found
    assert ("GV.RM", "citations-exist") in found
    assert ("GV.RR", "citations-exist") not in found  # "Handbook" is not a declared key
    assert ("GV.RR", "evidence-cited") in found


def test_citations_exist_needs_sources() -> None:
    result = run(
        RunInputs(
            analysis=InputFile("r.md", report_md().encode()),
            use_case="uc1",
            org_config=InputFile("org.yaml", ORG),
        )
    )
    assert [n.rule_id for n in result.report.run.not_run] == ["sp1353-ipd.uc1.citations-exist"]


def test_not_addressed_needs_no_citation_and_must_not_cite() -> None:
    found = run_md(
        report_md(
            statuses={"GV.SC": "Not addressed", "GV.OV": "Not addressed"},
            evidence={"GV.OV": "None of the three artifacts covers oversight."},
        )
    )
    assert ("GV.SC", "not-addressed-uncited") in found
    assert ("GV.OV", "evidence-cited") not in found
    assert ("GV.OV", "not-addressed-uncited") not in found


def test_matrix_must_agree_with_the_body() -> None:
    found = run_md(report_md(matrix={"GV.RR": "Aligned"}))
    assert found == {("GV.RR", "matrix-agrees")}


def test_out_of_scope_language_in_sections_and_evidence() -> None:
    found = run_md(
        report_md(
            evidence={"GV.RM": "Policy §2.1 puts the bank at maturity level 2."},
            extra="We recommend a single risk owner.",
        )
    )
    assert ("GV.RM", "no-maturity") in found
    assert (None, "no-remediation") in found


def test_citation_keys_must_be_declared() -> None:
    result = run(RunInputs(analysis=InputFile("r.md", report_md().encode()), use_case="uc1"))
    rules = {f.rule_id for f in result.report.findings}
    assert "sp1353-ipd.uc1.citation-kinds" in rules


def test_abbreviated_prompt_needs_no_scope_or_matrix_and_any_order() -> None:
    text = report_md(order=["GV.RM", "GV.OC", "GV.RR", "GV.PO", "GV.OV", "GV.SC"])
    text = text.split("## 6. Appendix")[0].replace("## 1. Scope and evidence base", "")
    assert run_md(text, variant="abbreviated") == set()


# --- example ----------------------------------------------------------------------------------

UC1_EXPECTED = EXAMPLE / "uc1" / "expected"
OUTPUTS = ("findings.json", "findings.sarif", "report.md", "report.html")
PLANTED = {
    ("GV.OC", "citations-exist"),
    ("GV.RM", "no-maturity"),
    ("GV.RR", "category-set"),
    ("GV.PO", "evidence-cited"),
    ("GV.OV", "status-vocabulary"),
    ("GV.SC", "not-addressed-uncited"),
    ("ID.RA", "category-set"),
    ("GV.RR", "matrix-agrees"),
    (None, "matrix-legend"),
    (None, "scope-statements"),
    (None, "breakdown-topics"),
    (None, "no-remediation"),
}


# A report whose only Category has neither status nor evidence, and thin implications.
THIN = (
    b"# R\n\n## 3. GV evaluation\n\n### Organizational Context (GV.OC)\n\n"
    b"## 5. Governance risk implications\n\nNothing to add.\n"
)


def test_uc1_planted_mistakes_are_caught_and_nothing_else() -> None:
    found = {
        (f.location.outcome_id, f.rule_id.removeprefix("sp1353-ipd.uc1."))
        for f in run(demo_inputs(use_case="uc1")).report.findings
    }
    assert found == PLANTED


def test_every_uc1_rule_fires_on_the_examples() -> None:
    """Each UC1 rule has at least one fixture that triggers it: the planted example, or an
    empty or thin report with no citation keys."""
    fired = {f.rule_id for f in run(demo_inputs(use_case="uc1")).report.findings}
    for text in (b"# Nothing here\n", THIN):
        empty = RunInputs(analysis=InputFile("empty.md", text), use_case="uc1")
        fired |= {f.rule_id for f in run(empty).report.findings}
    rules = {r.spec.id for r in resolve(["sp1353-ipd.uc1"]).rules}
    assert rules - fired == set()


def test_every_abbreviated_uc1_rule_fires() -> None:
    planted = dataclasses.replace(demo_inputs(use_case="uc1"), prompt_variant="abbreviated")
    fired = {f.rule_id for f in run(planted).report.findings}
    for text in (b"# Nothing\n", THIN):
        empty = RunInputs(
            analysis=InputFile("empty.md", text), use_case="uc1", prompt_variant="abbreviated"
        )
        fired |= {f.rule_id for f in run(empty).report.findings}
    rules = {r.spec.id for r in resolve(["sp1353-ipd-abbreviated.uc1"]).rules}
    assert rules - fired == set()


def test_uc1_demo_reproduces_expected_reports(tmp_path: Path) -> None:
    result = CliRunner().invoke(app, ["demo", "--use-case", "uc1", "--out", str(tmp_path)])
    assert result.exit_code == 0, result.output
    assert sorted(p.name for p in tmp_path.iterdir() if p.is_file()) == sorted(
        OUTPUTS
    )  # no annotated workbook
    for name in OUTPUTS:
        assert (tmp_path / name).read_bytes() == (UC1_EXPECTED / name).read_bytes(), (
            f"{name} differs from examples/device-lifecycle/uc1/expected; if the change is "
            "deliberate, run scripts/update_golden.py and explain it in the commit message"
        )


def test_clean_uc1_in_word_and_markdown_has_zero_findings() -> None:
    inputs = clean_example_inputs("uc1")
    assert run(inputs).report.findings == []
    assert run(inputs).report.run.not_run == []
    md = EXAMPLE / "clean" / "analysis-uc1-clean.md"
    as_md = run(dataclasses.replace(inputs, analysis=InputFile.from_path(md))).report
    assert as_md.findings == [] and as_md.run.not_run == []


def test_document_locations_in_reports(tmp_path: Path) -> None:
    report = run(demo_inputs(use_case="uc1")).report
    write_reports(report, tmp_path, list(FORMATS))
    md = (tmp_path / "report.md").read_text("utf-8")
    html = (tmp_path / "report.html").read_text("utf-8")
    assert "| # | Outcome | Where |" in md
    assert '- Location: Section "3. GV evaluation", Status' in md
    assert "Section “3. GV evaluation”, Evidence" in html
    assert "Cell text" not in md and "Cell text" not in html
    sarif = json.loads(to_sarif(report))
    loc = sarif["runs"][0]["results"][0]["locations"][0]
    assert "region" not in loc["physicalLocation"]  # .docx paragraphs are not lines


def test_markdown_findings_point_at_lines() -> None:
    report: FindingsReport = run(
        RunInputs(
            analysis=InputFile("r.md", report_md(statuses={"GV.OC": "Fine"}).encode()),
            use_case="uc1",
            sources=SOURCES,
            org_config=InputFile("org.yaml", ORG),
        )
    ).report
    sarif = json.loads(to_sarif(report))
    region = sarif["runs"][0]["results"][0]["locations"][0]["physicalLocation"]["region"]
    line = report_md(statuses={"GV.OC": "Fine"}).splitlines()[region["startLine"] - 1]
    assert "Organizational Context (GV.OC)" in line
