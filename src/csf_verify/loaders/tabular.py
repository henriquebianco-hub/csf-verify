"""Read XLSX or CSV into plain grids of text, one per sheet."""

from __future__ import annotations

import csv
import io

import openpyxl
from openpyxl.utils import get_column_letter

from csf_verify.loaders import InputFile, clean_text

Grid = list[list[str]]

# A CSF analysis has 134 rows and a system-of-record file is far smaller. A formatted-only cell
# far below the data makes openpyxl report a huge max_row; reading it would use gigabytes.
MAX_SHEET_ROWS = 200_000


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
        return _read_xlsx(file.data, file.name)
    if file.suffix in (".csv", ".txt", ".tsv"):
        return {file.stem: _read_csv(file.data, file.name)}
    raise TableError(f"{file.name}: unsupported table format {file.suffix!r} (use .xlsx or .csv)")


def _read_xlsx(data: bytes, name: str = "workbook") -> dict[str, Grid]:
    try:
        wb = openpyxl.load_workbook(io.BytesIO(data), data_only=True)
        wb_formulas = openpyxl.load_workbook(io.BytesIO(data), data_only=False)
    except Exception as exc:  # openpyxl raises several unrelated types
        raise TableError(f"{name}: not a readable Excel workbook ({exc})") from exc
    grids: dict[str, Grid] = {}
    for ws in wb.worksheets:
        if ws.max_row > MAX_SHEET_ROWS:
            raise TableError(
                f"{name}: sheet {ws.title!r} has {ws.max_row} rows; the limit is "
                f"{MAX_SHEET_ROWS}. Remove formatting from the empty rows below the data."
            )
        uncached = [
            c.coordinate
            for row in wb_formulas[ws.title].iter_rows()
            for c in row
            if c.data_type == "f" and ws[c.coordinate].value is None
        ]
        if uncached:
            raise TableError(
                f"{name}: {len(uncached)} formula cell(s) have no cached value (for example "
                f"{ws.title}!{uncached[0]}). Open and save the workbook in Excel/LibreOffice, "
                "or paste the values, then try again."
            )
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


# A long policy extract pasted into one cell can pass the csv module's 128 KiB default.
MAX_CSV_FIELD = 16 * 1024 * 1024


def _decode(data: bytes, name: str) -> str:
    """CSV text: UTF-8 (with or without BOM), UTF-16 with a BOM (Excel's "Unicode Text"), or
    Windows-1252 (Excel's plain "CSV" on Windows)."""
    if data.startswith((b"\xff\xfe", b"\xfe\xff")):
        return data.decode("utf-16")
    try:
        return data.decode("utf-8-sig")
    except UnicodeDecodeError:
        pass
    try:
        return data.decode("cp1252")
    except UnicodeDecodeError:
        raise TableError(
            f'{name}: the text is neither UTF-8 nor Windows-1252. Save it as "CSV UTF-8" and '
            "try again."
        ) from None


def _delimiter(text: str) -> str:
    """Comma, unless the header line has more semicolons or tabs: Excel in many European and
    Latin American locales saves "CSV" with semicolons, and "Unicode Text" with tabs."""
    first = next((line for line in text.splitlines() if line.strip()), "")
    counts = {d: first.count(d) for d in (",", ";", "\t")}
    best = max(counts, key=lambda d: counts[d])
    return best if counts[best] > counts[","] else ","


def _read_csv(data: bytes, name: str = "table.csv") -> Grid:
    text = _decode(data, name)
    limit = csv.field_size_limit()
    csv.field_size_limit(max(limit, MAX_CSV_FIELD))
    try:
        rows = list(csv.reader(io.StringIO(text), delimiter=_delimiter(text)))
    except csv.Error as exc:
        raise TableError(f"{name}: not a readable CSV file ({exc})") from None
    finally:
        csv.field_size_limit(limit)
    return [[clean_text(v) for v in row] for row in rows]


def cell(grid_row: list[str], index: int) -> str:
    return grid_row[index] if index < len(grid_row) else ""
