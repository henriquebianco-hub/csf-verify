"""A list of selected outcomes (such as a community profile), read from a workbook or CSV.

Which sheet, which header names and which priority values mean "not selected" are a rule's
params (see the ``selection_covered`` check type); this module only reads the table.
"""

from __future__ import annotations

from dataclasses import dataclass, field

from csf_verify.loaders import InputFile
from csf_verify.loaders.tabular import Grid, TableError, cell, read_grids

HEADER_SEARCH_ROWS = 20


@dataclass(frozen=True)
class SelectedOutcome:
    outcome_id: str
    priority: str = ""
    rationale: str = ""
    row: int = 0  # 1-based row in the selection file


@dataclass(frozen=True)
class Selection:
    """The outcomes a selection file selects, in file order, each listed once."""

    name: str  # the profile's own name, else the file name
    file: str
    sheet: str
    selected: list[SelectedOutcome] = field(default_factory=list)
    listed: int = 0  # outcome rows read, selected or not
    by_priority: bool = False  # False: no row gave a priority, so every listed row counts


@dataclass(frozen=True)
class SelectionLayout:
    """Where to read a selection file. Header names match at the start of a header cell,
    ignoring case and spacing ("Priority" matches "Priority (recommended)")."""

    id_headers: tuple[str, ...]
    priority_headers: tuple[str, ...] = ()
    rationale_headers: tuple[str, ...] = ()
    sheet: str = ""  # "" or absent: the first sheet with an ID header
    not_selected: tuple[str, ...] = ()  # priority values that mean the row is not selected
    name_sheet: str = ""  # a sheet of label/value rows holding the profile's name
    name_label: str = ""
    name_header: str = ""


def _norm(text: str) -> str:
    return " ".join(text.split()).casefold()


def _find(header: list[str], names: tuple[str, ...]) -> int | None:
    wanted = [_norm(n) for n in names]
    for i, c in enumerate(header):
        got = _norm(c)
        if got and any(got == w or got.startswith(w + " ") for w in wanted):
            return i
    return None


def _header_row(grid: Grid, names: tuple[str, ...]) -> int | None:
    for i, row in enumerate(grid[:HEADER_SEARCH_ROWS]):
        if _find(row, names) is not None:
            return i
    return None


def _name(grids: dict[str, Grid], layout: SelectionLayout) -> str:
    grid = grids.get(layout.name_sheet) if layout.name_sheet else None
    if not grid or not layout.name_label:
        return ""
    h = _header_row(grid, (layout.name_header,)) if layout.name_header else None
    col = _find(grid[h], (layout.name_header,)) if h is not None else None
    start = h + 1 if h is not None else 0
    for row in grid[start:]:
        if row and _norm(row[0]) == _norm(layout.name_label):
            if col is not None:
                return cell(row, col)
            return next((c for c in row[1:] if c), "")
    return ""


def read_selection(file: InputFile, layout: SelectionLayout) -> Selection:
    """Read the selected outcomes. When any row gives a priority, a row is selected when its
    priority is filled and is not one of ``not_selected``; when none does, the file is a plain
    list and every listed outcome is selected."""
    grids = read_grids(file)
    candidates = [layout.sheet] if layout.sheet in grids else list(grids)
    sheet, grid, h = "", [], None
    for name in candidates:
        h = _header_row(grids[name], layout.id_headers)
        if h is not None:
            sheet, grid = name, grids[name]
            break
    if h is None:
        raise TableError(
            f"{file.name}: no column headed {' or '.join(repr(n) for n in layout.id_headers)} "
            "in the first rows of any sheet, so the selected outcomes cannot be read."
        )
    header = grid[h]
    id_col = _find(header, layout.id_headers)
    assert id_col is not None
    pri_col = _find(header, layout.priority_headers) if layout.priority_headers else None
    why_col = _find(header, layout.rationale_headers) if layout.rationale_headers else None

    listed: list[SelectedOutcome] = []
    seen: set[str] = set()
    for n, row in enumerate(grid[h + 1 :], start=h + 2):
        oid = " ".join(cell(row, id_col).split())
        if not oid or oid in seen:
            continue
        seen.add(oid)
        listed.append(
            SelectedOutcome(
                outcome_id=oid,
                priority=cell(row, pri_col) if pri_col is not None else "",
                rationale=cell(row, why_col) if why_col is not None else "",
                row=n,
            )
        )
    if not listed:
        raise TableError(f"{file.name}: sheet {sheet!r} lists no outcome IDs.")
    by_priority = any(o.priority for o in listed)
    off = {_norm(v) for v in layout.not_selected}
    selected = [
        o for o in listed if not by_priority or (o.priority and _norm(o.priority) not in off)
    ]
    return Selection(
        name=_name(grids, layout) or file.stem,
        file=file.name,
        sheet=sheet,
        selected=selected,
        listed=len(listed),
        by_priority=by_priority,
    )
