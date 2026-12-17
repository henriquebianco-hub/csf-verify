"""System of record (inventory, control status) and the risk register, as rows of text fields."""

from __future__ import annotations

from collections.abc import Iterable

from csf_verify.loaders import InputFile
from csf_verify.loaders.tabular import read_grids
from csf_verify.models import Record


def _header_index(grid: list[list[str]], header_names: Iterable[str]) -> int:
    names = {n.strip().lower() for n in header_names}
    if names:
        for i, row in enumerate(grid[:50]):
            if any(c.strip().lower() in names for c in row):
                return i
    for i, row in enumerate(grid[:50]):
        if sum(1 for c in row if c) >= 2:
            return i
    return 0


def _names_header(grid: list[list[str]], header_names: Iterable[str]) -> bool:
    """A row in the first 50 holds two of ``header_names`` (an ID and a status column)."""
    names = {n.strip().lower() for n in header_names}
    need = min(2, len(names))
    return bool(names) and any(
        sum(c.strip().lower() in names for c in row) >= need for row in grid[:50]
    )


def load_records(file: InputFile, header_names: Iterable[str] = ()) -> list[Record]:
    """Read the first sheet that names one of ``header_names`` in its first rows (a risk register
    workbook often opens with a cover or instructions sheet), else the first sheet, or the CSV.
    The header row is the first row naming one of ``header_names``, or else the first row with
    two or more values."""
    grids = list(read_grids(file).values())
    grid = next((g for g in grids if _names_header(g, header_names)), grids[0] if grids else [])
    if not grid:
        return []
    h = _header_index(grid, header_names)
    header = [" ".join(c.split()) for c in grid[h]]
    records: list[Record] = []
    for n, row in enumerate(grid[h + 1 :], start=h + 2):
        if not any(row):
            continue
        fields = {name: (row[i] if i < len(row) else "") for i, name in enumerate(header) if name}
        records.append(Record(set=file.stem, fields=fields, row=n))
    return records


def field(record: Record, candidates: Iterable[str]) -> str:
    lowered = {k.lower(): v for k, v in record.fields.items()}
    for c in candidates:
        if c.lower() in lowered:
            return lowered[c.lower()]
    return ""
