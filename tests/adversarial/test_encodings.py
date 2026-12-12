"""CSV encodings and separators: accepted formats, and clean rejection of the rest."""

from __future__ import annotations

import csv
import io
from pathlib import Path

import openpyxl
import pytest

from csf_verify.examples import example_dir
from csf_verify.loaders.tabular import TableError
from tests.regressions.helpers import SHEET, run_analysis


def _rows() -> list[list[str]]:
    source = openpyxl.load_workbook(
        example_dir() / "clean" / "analysis-uc2-clean.xlsx", data_only=True
    )[SHEET]
    return [
        [
            "" if source.cell(r, c).value is None else str(source.cell(r, c).value)
            for c in range(1, 20)
        ]
        for r in range(1, source.max_row + 1)
    ]


def _write(path: Path, rows: list[list[str]], encoding: str, newline: str = "") -> None:
    with path.open("w", newline=newline, encoding=encoding) as f:
        writer = csv.writer(f)
        writer.writerows(rows)


def _run(path: Path):
    return run_analysis("uc2", path)


def test_utf8_bom(tmp_path: Path) -> None:
    p = tmp_path / "bom.csv"
    _write(p, _rows(), "utf-8-sig")
    assert _run(p).report.run.analysis.rows_checked == 134


def test_crlf(tmp_path: Path) -> None:
    p = tmp_path / "crlf.csv"
    _write(p, _rows(), "utf-8", newline="\r\n")
    assert _run(p).report.run.analysis.rows_checked == 134


def test_cp1252_fallback(tmp_path: Path) -> None:
    rows = _rows()
    rows[3][6] = "café requires it [POL-ISP §1.1]."  # G, row 4
    p = tmp_path / "cp1252.csv"
    _write(p, rows, "cp1252")
    assert _run(p).report.run.analysis.rows_checked == 134


def test_quoted_newline_in_a_cell(tmp_path: Path) -> None:
    rows = _rows()
    rows[3][6] = "line one\nline two [POL-ISP §1.1]."
    p = tmp_path / "newline.csv"
    _write(p, rows, "utf-8")
    assert _run(p).report.run.analysis.rows_checked == 134


def test_semicolon_export_does_not_crash(tmp_path: Path) -> None:
    p = tmp_path / "semicolon.csv"
    p.write_text("A\nGV.OC-01;text;here\n", encoding="utf-8")
    result = _run(p)
    assert result.report.run.analysis.rows_checked == 1


def test_csv_without_outcome_ids_is_a_clean_error(tmp_path: Path) -> None:
    p = tmp_path / "no-id.csv"
    p.write_text("B,G,H\nDescription,Policy,Strength\n", encoding="utf-8")
    with pytest.raises(TableError):
        _run(p)


def test_utf8_bom_and_crlf_together(tmp_path: Path) -> None:
    buffer = io.StringIO()
    writer = csv.writer(buffer, lineterminator="\r\n")
    writer.writerows(_rows())
    p = tmp_path / "bom-crlf.csv"
    p.write_bytes(b"\xef\xbb\xbf" + buffer.getvalue().encode("utf-8"))
    assert _run(p).report.run.analysis.rows_checked == 134
