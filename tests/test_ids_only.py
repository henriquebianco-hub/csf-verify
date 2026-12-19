"""--use-case ids: check only the CSF outcome identifiers in any file (loaders/scan.py)."""

from __future__ import annotations

import io
import json
import re
from pathlib import Path

import docx
import openpyxl
import pytest
from typer.testing import CliRunner

from csf_verify.browser import check as browser_check
from csf_verify.cli import app
from csf_verify.core import load_core
from csf_verify.engine import RunInputs, run
from csf_verify.loaders import InputFile
from csf_verify.loaders.scan import ScanError, load_scan
from csf_verify.profiles import ALWAYS_ON, resolve
from csf_verify.report.markdown import render_markdown

runner = CliRunner()
LAYOUT = resolve([*ALWAYS_ON, "csf-ids.any"]).layout

PLAN = """# Gap analysis

## Govern
GV.OC-01 is in place. GV.XX-01 is planned.

## Protect
- PR.AC-1 (old numbering), PR.AA-01 too, ID.IM-P1 and CM.AW-P9.
Not identifiers: XID.AM-01, ID.AM-01-b, PR.AA-01.5, GV alone.
Twice in one line: PR.AC-1 and PR.AC-1.
"""


def _md() -> InputFile:
    return InputFile("plan.md", PLAN.encode())


def _ids(file: InputFile) -> list[str]:
    return [r.outcome_id for r in load_scan(file, LAYOUT).rows]


def test_text_scan_finds_whole_identifiers_only() -> None:
    assert _ids(_md()) == [
        "GV.OC-01",
        "GV.XX-01",
        "PR.AC-1",
        "PR.AA-01",
        "ID.IM-P1",
        "CM.AW-P9",
        "PR.AC-1",
    ]


def test_text_rows_carry_line_and_section() -> None:
    rows = load_scan(_md(), LAYOUT).rows
    assert (rows[1].sheet, rows[1].row) == ("Govern", 4)
    assert (rows[2].sheet, rows[2].row) == ("Protect", 7)


def test_workbook_scan_reports_the_cell() -> None:
    wb = openpyxl.Workbook()
    ws = wb.active
    assert ws is not None
    ws.title = "Gaps"
    ws["C5"] = "Map to PR.DS-11 and PR.DS-99"
    buf = io.BytesIO()
    wb.save(buf)
    analysis = load_scan(InputFile("g.xlsx", buf.getvalue()), LAYOUT)
    assert analysis.format == "workbook"
    assert [(r.outcome_id, r.sheet, r.row, list(r.cells)) for r in analysis.rows] == [
        ("PR.DS-11", "Gaps", 5, ["C"]),
        ("PR.DS-99", "Gaps", 5, ["C"]),
    ]


def test_word_scan_reads_paragraphs_and_tables() -> None:
    d = docx.Document()
    d.add_heading("Plan", 1)
    d.add_paragraph("Do GV.OC-01 and GV.ZZ-03.")
    t = d.add_table(rows=2, cols=2)
    t.cell(1, 1).text = "ID.AM-1"
    buf = io.BytesIO()
    d.save(buf)
    rows = load_scan(InputFile("p.docx", buf.getvalue()), LAYOUT).rows
    assert [(r.outcome_id, r.sheet) for r in rows] == [
        ("GV.OC-01", "Plan"),
        ("GV.ZZ-03", "Plan"),
        ("ID.AM-1", "Plan"),
    ]


def test_unsupported_format_is_explained() -> None:
    with pytest.raises(ScanError, match="unsupported format"):
        load_scan(InputFile("a.pdf", b"%PDF"), LAYOUT)


def test_only_the_core_id_check_runs() -> None:
    result = run(RunInputs(analysis=_md(), use_case="ids"))
    report = result.report
    assert set(report.rules) == {
        "csf-2.0.core.id-valid",
        "privacy-framework-1.0.core.id-valid",
    }
    assert report.run.use_case == "ids"
    assert report.run.not_run == []
    by_id = {f.location.outcome_id: f for f in report.findings}
    # ID.IM-P1 is a Privacy Framework 1.0 outcome; CM.AW-P9 has its shape but is not in it.
    assert set(by_id) == {"GV.XX-01", "PR.AC-1", "CM.AW-P9"}
    assert "not in the Privacy Framework 1.0 Core" in by_id["CM.AW-P9"].message
    assert by_id["CM.AW-P9"].rule_id == "privacy-framework-1.0.core.id-valid"
    assert "withdrew" in by_id["PR.AC-1"].message
    assert by_id["GV.XX-01"].location.column == "text"
    assert report.run.notices[0].startswith("CSF identifiers only: 7 mentions")
    assert "Privacy Framework 1.0 identifiers against" in report.run.notices[0]


def test_report_names_the_mode_and_counts_mentions() -> None:
    result = run(RunInputs(analysis=_md(), use_case="ids"))
    md = render_markdown(result.report, load_core())
    assert "| Use case | None: CSF identifiers only |" in md
    assert "- Identifier mentions checked: 7" in md
    assert "Section “Govern”, line 4" in md or 'Section "Govern", line 4' in md


def test_a_file_with_no_identifiers_is_not_called_clean() -> None:
    result = run(RunInputs(analysis=InputFile("e.txt", b"nothing here\n"), use_case="ids"))
    md = render_markdown(result.report, load_core())
    assert "Nothing was checked: no CSF outcome identifier was found" in md
    assert "no CSF outcome identifier was found in the file" in result.report.run.notices[0]


def test_cli_checks_any_file_and_refuses_other_inputs(tmp_path: Path) -> None:
    plan = tmp_path / "plan.md"
    plan.write_text(PLAN, encoding="utf-8")
    r = runner.invoke(app, ["check", str(plan), "--use-case", "ids", "--out", str(tmp_path / "o")])
    assert r.exit_code == 1  # errors found
    assert "Checked 7 identifier mentions" in r.output
    findings = json.loads((tmp_path / "o" / "findings.json").read_text(encoding="utf-8"))
    assert len(findings["findings"]) == 4
    r = runner.invoke(app, ["check", str(plan), "--use-case", "ids", "--sources", str(tmp_path)])
    assert r.exit_code == 2
    # Typer's error box may be colored and wrapped (it is on CI): compare the plain words.
    plain = re.sub(r"\x1b\[[0-9;]*m", "", r.output)
    plain = " ".join(re.sub(r"[\u2500-\u257f]", " ", plain).split())
    assert "it does not use --sources" in plain


def test_browser_ignores_other_files_in_ids_mode(tmp_path: Path) -> None:
    plan = tmp_path / "plan.md"
    plan.write_text(PLAN, encoding="utf-8")
    other = tmp_path / "register.csv"
    other.write_text("id,title\n", encoding="utf-8")
    answer = json.loads(
        browser_check(
            json.dumps(
                {
                    "use_case": "ids",
                    "files": {
                        "analysis": [{"name": "plan.md", "path": str(plan)}],
                        "register": [{"name": "register.csv", "path": str(other)}],
                    },
                }
            ),
            str(tmp_path / "out"),
        )
    )
    assert answer["ok"] is True
    assert answer["summary"]["use_case"] == "ids"
    assert answer["summary"]["total"] == 4
