"""The annotated workbook: a new file (the input is untouched), cells filled by severity, a
findings column and a findings sheet, text that never becomes a formula, deterministic bytes."""

from __future__ import annotations

import io
from pathlib import Path

import openpyxl
import pytest
from openpyxl.utils import get_column_letter
from typer.testing import CliRunner

from csf_verify.cli import app
from csf_verify.engine import RunInputs, run
from csf_verify.examples import demo_inputs
from csf_verify.loaders import InputFile
from csf_verify.report.xlsx_annotate import FILL, annotate, annotated_name
from tests.conftest import EXAMPLE
from tests.helpers import LAYOUT, same_output


def _wb(data: bytes) -> openpyxl.Workbook:
    return openpyxl.load_workbook(io.BytesIO(data))


def test_annotated_copy_of_the_uc2_example() -> None:
    inputs = demo_inputs()
    before = inputs.analysis.data
    report = run(inputs).report
    data = annotate(report, inputs.analysis)
    assert inputs.analysis.data == before
    assert (EXAMPLE / "analysis-uc2.xlsx").read_bytes() == before  # never modified on disk
    wb = _wb(data)
    original = _wb(before)
    assert wb.sheetnames == [*original.sheetnames, "csf-verify findings"]
    ws = wb["Current and Target Profile"]
    col = original["Current and Target Profile"].max_column + 1
    assert ws.cell(row=1, column=col).value == "csf-verify findings"
    finding = next(f for f in report.findings if f.location.cell == "G19")
    assert finding.id in ws.cell(row=19, column=col).value
    assert ws["G19"].fill.start_color.rgb == "00" + FILL["error"].lstrip("#")
    listing = wb["csf-verify findings"]
    ids = [listing.cell(row=r, column=1).value for r in range(2, len(report.findings) + 2)]
    assert ids == [f.id for f in report.findings]
    assert listing["C2"].value == "Baseline (NIST as written)"
    # Untouched cells keep their values.
    assert ws["H2"].value == original["Current and Target Profile"]["H2"].value


def test_annotation_is_deterministic() -> None:
    inputs = demo_inputs(use_case="uc3")
    report = run(inputs).report
    assert annotate(report, inputs.analysis) == annotate(report, inputs.analysis)


def test_wrong_analysis_is_refused() -> None:
    report = run(demo_inputs()).report
    with pytest.raises(ValueError, match="not the analysis"):
        annotate(report, InputFile("other.xlsx", b"x"))


def test_cell_text_never_becomes_a_formula() -> None:
    inputs = demo_inputs()
    report = run(inputs).report
    hostile = '=HYPERLINK("http://example.invalid","x")'
    first = report.findings[0].model_copy(update={"evidence": hostile, "message": hostile})
    report = report.model_copy(update={"findings": [first, *report.findings[1:]]})
    out = _wb(annotate(report, inputs.analysis))
    listing = out["csf-verify findings"]
    assert listing["L2"].value == hostile
    for row in listing.iter_rows(min_row=2):
        for cell in row:
            assert cell.data_type != "f", cell.coordinate
    table = out["Current and Target Profile"]
    col = table.max_column
    assert all(c.data_type != "f" for c in table[get_column_letter(col)])


def test_csv_analysis_becomes_a_workbook() -> None:
    csv = "\n".join(
        [",".join(f'"{v}"' for v in LAYOUT.columns.values()), "GV.OC-01,x,,,,,G text,Gap"]
    )
    analysis = InputFile("analysis.csv", csv.encode())
    report = run(RunInputs(analysis=analysis)).report
    wb = _wb(annotate(report, analysis))
    assert wb.sheetnames == ["analysis", "csf-verify findings"]
    assert annotated_name("analysis.csv") == "analysis.annotated.xlsx"


def test_report_command_writes_the_workbook_only_with_the_analysis(tmp_path: Path) -> None:
    findings = str(EXAMPLE / "expected" / "findings.json")
    r = CliRunner().invoke(app, ["report", findings, "--out", str(tmp_path / "a")])
    assert r.exit_code == 0 and not list((tmp_path / "a").glob("*.xlsx"))
    r = CliRunner().invoke(
        app,
        [
            "report",
            findings,
            "--out",
            str(tmp_path / "b"),
            "--analysis",
            str(EXAMPLE / "analysis-uc2.xlsx"),
        ],
    )
    assert r.exit_code == 0, r.output
    assert same_output(
        tmp_path / "b" / "analysis-uc2.annotated.xlsx",
        EXAMPLE / "expected" / "analysis-uc2.annotated.xlsx",
    )
    r = CliRunner().invoke(
        app,
        [
            "report",
            findings,
            "--out",
            str(tmp_path / "c"),
            "--analysis",
            str(EXAMPLE / "uc3" / "analysis-uc3.xlsx"),
        ],
    )
    assert r.exit_code == 2
