"""Find CSF outcome identifiers anywhere in a file ("CSF identifiers only").

Used for files that did not come from an SP 1353 prompt, such as a gap analysis, an
implementation plan or a vendor's own template. Every identifier the profile's ``scan_pattern``
finds becomes one row of the analysis, at the cell (workbook), line (text) or paragraph (Word)
where it was written. Nothing else in the file is read as a claim.
"""

from __future__ import annotations

import re

from csf_verify.loaders import InputFile
from csf_verify.loaders.document import read_docx
from csf_verify.loaders.tabular import column_letter, read_grids
from csf_verify.models import Analysis, AnalysisFormat, Row
from csf_verify.profiles import LayoutSpec

TABLE_SUFFIXES = (".xlsx", ".xlsm", ".csv", ".tsv")
TEXT_SUFFIXES = (".md", ".markdown", ".txt", ".json")
SUFFIXES = (*TABLE_SUFFIXES, ".docx", *TEXT_SUFFIXES)
# The cell column a text line or Word paragraph is reported in. Reports show it as "Text".
TEXT_COLUMN = "text"

_MD_HEADING = re.compile(r"^\s{0,3}#{1,6}\s+(.*?)\s*#*\s*$")


class ScanError(ValueError):
    """The file cannot be read for identifiers."""


def _ids(pattern: re.Pattern[str], text: str) -> list[str]:
    seen: list[str] = []
    for m in pattern.finditer(text):
        if m.group(0) not in seen:
            seen.append(m.group(0))
    return seen


def _table_rows(file: InputFile, pattern: re.Pattern[str]) -> tuple[str, list[Row]]:
    grids = read_grids(file)
    rows: list[Row] = []
    for sheet, grid in grids.items():
        for r, values in enumerate(grid, 1):
            for c, value in enumerate(values):
                for oid in _ids(pattern, value):
                    col = column_letter(c)
                    rows.append(Row(outcome_id=oid, sheet=sheet, row=r, cells={col: value}))
    return next(iter(grids), ""), rows


def _text_rows(file: InputFile, pattern: re.Pattern[str]) -> list[Row]:
    text = file.data.decode("utf-8-sig", errors="replace")
    markdown = file.suffix in (".md", ".markdown")
    section = ""
    rows: list[Row] = []
    for n, line in enumerate(text.splitlines(), 1):
        heading = _MD_HEADING.match(line) if markdown else None
        if heading:
            section = heading.group(1).strip()
        for oid in _ids(pattern, line):
            cell = " ".join(line.split())
            rows.append(Row(outcome_id=oid, sheet=section, row=n, cells={TEXT_COLUMN: cell}))
    return rows


def _docx_rows(file: InputFile, pattern: re.Pattern[str]) -> list[Row]:
    section = ""
    rows: list[Row] = []
    for block in read_docx(file.data):
        if block.kind == "heading":
            section = block.text
        lines = (
            [(block.number + i, " | ".join(c for c in r if c)) for i, r in enumerate(block.rows, 1)]
            if block.kind == "table"
            else [(block.number, block.text)]
        )
        for number, line in lines:
            for oid in _ids(pattern, line):
                rows.append(
                    Row(outcome_id=oid, sheet=section, row=number, cells={TEXT_COLUMN: line})
                )
    return rows


def load_scan(file: InputFile, layout: LayoutSpec) -> Analysis:
    """Every CSF outcome identifier in ``file``, as rows in the order they were written."""
    if not layout.scan_pattern:
        raise ScanError("the profile has no scan_pattern")
    pattern = re.compile(layout.scan_pattern)
    fmt: AnalysisFormat
    sheet = ""
    if file.suffix in TABLE_SUFFIXES:
        fmt = "workbook"
        sheet, rows = _table_rows(file, pattern)
    elif file.suffix == ".docx":
        fmt, rows = "docx", _docx_rows(file, pattern)
    elif file.suffix in TEXT_SUFFIXES:
        fmt, rows = "markdown", _text_rows(file, pattern)
    else:
        raise ScanError(
            f"{file.name}: unsupported format {file.suffix!r} for checking identifiers "
            f"(use {', '.join(SUFFIXES)})"
        )
    return Analysis(name=file.name, sha256=file.sha256, sheet=sheet, rows=rows, format=fmt)
