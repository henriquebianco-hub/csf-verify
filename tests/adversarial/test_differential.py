"""CSV and XLSX of the same analysis must produce the same table findings; JSON round-trips."""

from __future__ import annotations

import csv
import dataclasses
from pathlib import Path

import openpyxl

from csf_verify.engine import run
from csf_verify.examples import demo_inputs, example_dir
from csf_verify.loaders import InputFile
from csf_verify.report.json import from_json, to_json
from tests.regressions.helpers import SHEET

TABLE_RULES = {
    "sp1353-ipd.uc2.row-set",
    "sp1353-ipd.uc2.no-blank",
    "sp1353-ipd.uc2.h-prefix",
    "sp1353-ipd.uc2.g-word-limit",
    "sp1353-ipd.uc2.h-word-limit",
    "sp1353-ipd.uc2.citation-required",
    # open-risk-not-control is excluded: it maps the AI's "RR-04" through the analysis's
    # Source register sheet, which a single-table CSV does not carry. Pass --ai-register
    # separately to compare it.
    "sp1353-ipd.uc2.strength-not-observed",
    "sp1353-ipd.uc2.strength-practice-source",
    "sp1353-ipd.uc2.not-observed-marker",
    "sp1353-ipd.uc2.gap-vs-undetermined",
    "sp1353-ipd.uc2.target-columns-empty",
    "sp1353-ipd.uc2.scope-fence-terms",
    "sp1353-ipd.uc2.records-agree",
    "csf-2.0.core.id-valid",
    "csf-2.0.core.text-matches",
}


def _csv_of_analysis(path: Path, out: Path) -> Path:
    source = openpyxl.load_workbook(path, data_only=True)[SHEET]
    rows = [[source.cell(r, c).value for c in range(1, 20)] for r in range(1, source.max_row + 1)]
    with out.open("w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        for row in rows:
            writer.writerow(["" if value is None else value for value in row])
    return out


def _keys(report) -> set[tuple[str, str | None, str | None]]:
    return {
        (f.rule_id, f.location.outcome_id, f.location.column)
        for f in report.findings
        if f.rule_id in TABLE_RULES
    }


def test_csv_and_xlsx_table_findings_agree(tmp_path: Path) -> None:
    analysis = example_dir() / "analysis-uc2.xlsx"
    xlsx = run(demo_inputs())
    csv_path = _csv_of_analysis(analysis, tmp_path / "analysis.csv")
    csv_result = run(dataclasses.replace(demo_inputs(), analysis=InputFile.from_path(csv_path)))
    assert _keys(xlsx.report) == _keys(csv_result.report)


def test_findings_json_round_trips() -> None:
    text = to_json(run(demo_inputs()).report)
    assert to_json(from_json(text)) == text
