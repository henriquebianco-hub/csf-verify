"""Read XLSX or CSV into plain grids of text, one per sheet."""

from __future__ import annotations

import csv
import io

import openpyxl
from openpyxl.utils import get_column_letter

from csf_verify.loaders import InputFile, clean_text

Grid = list[list[str]]


class TableError(ValueError):
    pass


def column_letter(index: int) -> str:
    """0-based column index -> spreadsheet letter."""
    return str(get_column_letter(index + 1))


def read_grids(file: InputFile) -> dict[str, Grid]:
    """Return every sheet as a grid of text. CSV files become one sheet named after the file.

    Merged cells take the merged range's top-left value in every cell they cover, because AI
    tools often merge cells and each covered row should read as written.
    """
    if file.suffix in (".xlsx", ".xlsm"):
        return _read_xlsx(file.data)
    if file.suffix in (".csv", ".txt"):
        return {file.stem: _read_csv(file.data)}
    raise TableError(f"{file.name}: unsupported table format {file.suffix!r} (use .xlsx or .csv)")


def _read_xlsx(data: bytes) -> dict[str, Grid]:
    try:
        wb = openpyxl.load_workbook(io.BytesIO(data), data_only=True)
    except Exception as exc:  # openpyxl raises several unrelated types
        raise TableError(f"cannot read workbook: {exc}") from exc
    grids: dict[str, Grid] = {}
    for ws in wb.worksheets:
        grid: Grid = [
            [clean_text(v) for v in row]
            for row in ws.iter_rows(min_row=1, max_row=ws.max_row, values_only=True)
        ]
        for rng in ws.merged_cells.ranges:
            top = grid[rng.min_row - 1][rng.min_col - 1] if rng.min_row <= len(grid) else ""
            for r in range(rng.min_row, min(rng.max_row, len(grid)) + 1):
                row = grid[r - 1]
                for c in range(rng.min_col, rng.max_col + 1):
                    while len(row) < c:
                        row.append("")
                    row[c - 1] = top
        grids[ws.title] = grid
    return grids


def _read_csv(data: bytes) -> Grid:
    try:
        text = data.decode("utf-8-sig")
    except UnicodeDecodeError:
        text = data.decode("cp1252")
    return [[clean_text(v) for v in row] for row in csv.reader(io.StringIO(text))]


def cell(grid_row: list[str], index: int) -> str:
    return grid_row[index] if index < len(grid_row) else ""
