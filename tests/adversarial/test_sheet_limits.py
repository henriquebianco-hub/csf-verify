"""A formatting-only cell far below the data must not make the loader read a huge sheet."""

from __future__ import annotations

from pathlib import Path

import openpyxl
import pytest
from openpyxl.styles import PatternFill

from csf_verify.loaders.tabular import MAX_SHEET_ROWS, TableError
from tests.regressions.helpers import SHEET, run_analysis


def test_sheet_with_formatting_only_rows_is_rejected(tmp_path: Path) -> None:
    path = tmp_path / "huge.xlsx"
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = SHEET
    ws["A1"] = "CSF Outcome (Function, Category, or Subcategory)"
    ws["A2"] = "GV.OC-01"
    ws.cell(MAX_SHEET_ROWS + 1, 1).fill = PatternFill("solid", fgColor="FFFF00")
    wb.save(path)

    with pytest.raises(TableError, match="rows"):
        run_analysis("uc2", path)


def test_a_normal_sheet_is_not_rejected(tmp_path: Path) -> None:
    from tests.regressions.helpers import clean_analysis

    path = clean_analysis("uc2", tmp_path)
    assert run_analysis("uc2", path).report.run.analysis.rows_checked == 134
