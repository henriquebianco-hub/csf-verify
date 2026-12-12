"""Adversarial workbook/CSV variants: no unexpected exception, deterministic, schema-valid."""

from __future__ import annotations

import csv
import json
from collections.abc import Callable
from datetime import date
from pathlib import Path

import jsonschema
import openpyxl
import pytest

from csf_verify.examples import example_dir
from csf_verify.loaders.tabular import TableError
from csf_verify.report.json import to_json
from tests.regressions.helpers import (
    SHEET,
    add_row,
    clean_analysis,
    run_analysis,
    set_cell,
    sheet,
)

ROOT = Path(__file__).resolve().parents[2]
SCHEMA = json.loads((ROOT / "schemas" / "findings.schema.json").read_text("utf-8"))


def _clean(tmp_path: Path) -> Path:
    return clean_analysis("uc2", tmp_path)


def merged_cells(tmp_path: Path) -> Path:
    p = _clean(tmp_path)
    wb, ws = sheet(p)
    ws.merge_cells("G4:G5")
    wb.save(p)
    return p


def hidden_sheet(tmp_path: Path) -> Path:
    p = _clean(tmp_path)
    wb = openpyxl.load_workbook(p)
    wb["Source register"].sheet_state = "hidden"
    wb.save(p)
    return p


def formula_cells(tmp_path: Path) -> Path:
    p = _clean(tmp_path)
    wb, ws = sheet(p)
    set_cell(ws, "GV.OC-01", "G", '=CONCAT("Policy ","[POL-ISP §1.1].")')
    set_cell(ws, "GV.OC-01", "H", '=CONCAT("Strength — ","[INT-CISO].")')
    wb.save(p)
    return p


def unicode_text(tmp_path: Path) -> Path:
    p = _clean(tmp_path)
    wb, ws = sheet(p)
    set_cell(ws, "GV.OC-01", "G", "Политика 😀 — 政策 requires it [POL-ISP §1.1].")
    set_cell(ws, "GV.OC-01", "H", "Strength — تأیید شد [INT-CISO].")
    wb.save(p)
    return p


def error_value(tmp_path: Path) -> Path:
    p = _clean(tmp_path)
    wb, ws = sheet(p)
    set_cell(ws, "GV.OC-01", "G", "#REF!")
    set_cell(ws, "GV.OC-01", "H", "#N/A")
    wb.save(p)
    return p


def date_and_number(tmp_path: Path) -> Path:
    p = _clean(tmp_path)
    wb, ws = sheet(p)
    set_cell(ws, "GV.OC-01", "G", date(2026, 12, 12))
    set_cell(ws, "GV.OC-01", "H", 42)
    wb.save(p)
    return p


def duplicate_id(tmp_path: Path) -> Path:
    p = _clean(tmp_path)
    wb, ws = sheet(p)
    add_row(ws, A="GV.OC-01", B="Duplicate", G="Policy [POL-ISP §1.1].", H="Gap — none [INT-CISO].")
    wb.save(p)
    return p


def long_cell(tmp_path: Path) -> Path:
    p = _clean(tmp_path)
    wb, ws = sheet(p)
    set_cell(ws, "GV.OC-01", "G", "word " * 5000)
    wb.save(p)
    return p


def blank_headers(tmp_path: Path) -> Path:
    p = _clean(tmp_path)
    wb, ws = sheet(p)
    for column in "ABGH":
        ws[f"{column}1"] = None
    wb.save(p)
    return p


def title_row_csv(tmp_path: Path) -> Path:
    source = openpyxl.load_workbook(
        example_dir() / "clean" / "analysis-uc2-clean.xlsx", data_only=True
    )[SHEET]
    rows = [[source.cell(r, c).value for c in range(1, 20)] for r in range(1, source.max_row + 1)]
    p = tmp_path / "title-row.csv"
    with p.open("w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["CSF 2.0 Current State Profile"])
        for row in rows:
            writer.writerow(["" if value is None else value for value in row])
    return p


VARIANTS: dict[str, Callable[[Path], Path]] = {
    "merged_cells": merged_cells,
    "hidden_sheet": hidden_sheet,
    "formula_cells": formula_cells,
    "unicode_text": unicode_text,
    "error_value": error_value,
    "date_and_number": date_and_number,
    "duplicate_id": duplicate_id,
    "long_cell": long_cell,
    "blank_headers": blank_headers,
    "title_row_csv": title_row_csv,
}


@pytest.mark.parametrize("build", VARIANTS.values(), ids=VARIANTS.keys())
def test_variant_is_a_report_or_a_clean_input_error(
    tmp_path: Path, build: Callable[[Path], Path]
) -> None:
    path = build(tmp_path)
    try:
        result = run_analysis("uc2", path)
    except (TableError, ValueError):
        return  # a clear input error is acceptable; a traceback is not
    text = to_json(result.report)
    jsonschema.validate(json.loads(text), SCHEMA)
    assert to_json(run_analysis("uc2", path).report) == text


def test_csv_without_outcome_ids_is_a_clean_input_error(tmp_path: Path) -> None:
    p = tmp_path / "no-ids.csv"
    p.write_text("B,G,H\nDescription,Policy,Strength\n", encoding="utf-8")
    with pytest.raises(TableError):
        run_analysis("uc2", p)
