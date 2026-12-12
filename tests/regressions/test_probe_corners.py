"""Corner-case probes from the audit, as regressions.

P1 (invalid user regex) is fixed on this branch. P2 (newline), P3 (formula cells) and P4 (title
row) are known gaps: they assert the behaviour we want and are ``xfail`` until fixed.
"""

from __future__ import annotations

import csv
from pathlib import Path

import openpyxl
import pytest

from csf_verify.config import load_org_config_bytes
from csf_verify.examples import example_dir
from tests.regressions.helpers import (
    SHEET,
    by_rule,
    clean_analysis,
    run_analysis,
    set_cell,
    sheet,
)


def test_p1_invalid_citation_regex_is_an_input_error() -> None:
    with pytest.raises(ValueError, match="not a valid regular expression"):
        load_org_config_bytes(b"citations:\n  patterns:\n    policy: '('\n")


def test_p1_invalid_claim_pattern_is_an_input_error() -> None:
    data = b"""
organization: x
record_checks:
  - id: x
    description: x
    record_set: inventory
    columns: [G]
    claim_pattern: "("
    field: support_end
    op: date_on_or_after
    value: "2026-01-01"
"""
    with pytest.raises(ValueError, match="not a valid regular expression"):
        load_org_config_bytes(data)


@pytest.mark.xfail(strict=False, reason="P3: data_only=True reads an uncached formula as blank")
def test_p3_formula_cell_is_not_blank(tmp_path: Path) -> None:
    p = clean_analysis("uc2", tmp_path)
    wb, ws = sheet(p)
    set_cell(ws, "GV.OC-01", "G", '=CONCAT("Policy requires it ","[POL-ISP §1.1].")')
    set_cell(ws, "GV.OC-01", "H", '=CONCAT("Strength — staff confirm it ","[INT-CISO].")')
    wb.save(p)

    findings = run_analysis("uc2", p).report.findings
    assert [f for f in findings if f.location.outcome_id == "GV.OC-01"] == []


@pytest.mark.xfail(strict=False, reason="P4: a title row is read as the header, the header as data")
def test_p4_title_row_above_header_is_not_data(tmp_path: Path) -> None:
    source = openpyxl.load_workbook(
        example_dir() / "clean" / "analysis-uc2-clean.xlsx", data_only=True
    )[SHEET]
    rows = [[source.cell(r, c).value for c in range(1, 9)] for r in range(1, source.max_row + 1)]
    p = tmp_path / "title-row.csv"
    with p.open("w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["CSF 2.0 Current State Profile — Larkspur Fleet Services"])
        for row in rows:
            writer.writerow(["" if value is None else value for value in row])

    findings = run_analysis("uc2", p).report.findings
    header = [
        f for f in by_rule(findings, "core.id-valid") if "CSF Outcome" in str(f.location.outcome_id)
    ]
    assert header == []
