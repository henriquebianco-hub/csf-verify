"""Load the AI-generated analysis: the profile table plus the parts outside it (the AI's own
source register, the assumptions table and the verification section)."""

from __future__ import annotations

import re
from collections.abc import Iterable

from openpyxl.utils import column_index_from_string

from csf_verify.core import level_of, parse_outcome_id
from csf_verify.loaders import InputFile
from csf_verify.loaders.tabular import Grid, TableError, cell, column_letter, read_grids
from csf_verify.models import Analysis, AssumptionEntry, RegisterEntry, Row, Section
from csf_verify.profiles import CitationsSpec, LayoutSpec


def _norm(name: str) -> str:
    return re.sub(r"[^a-z0-9]+", " ", name.lower()).strip()


def find_sheet(grids: dict[str, Grid], names: Iterable[str]) -> str | None:
    wanted = {_norm(n) for n in names}
    for title in grids:
        if _norm(title) in wanted:
            return title
    for title in grids:  # "1. Source register (part 1)" still names the source register
        if any(w and w in _norm(title) for w in wanted):
            return title
    return None


# A sheet a prompt runner adds to say the analysis came from a variant of the published prompt
# (csf-verify's own convention, not NIST's): rows of "key | value", such as
# "Variant | split-by-function". The checks ignore it; the report states the variant.
VARIANT_SHEET = "Prompt variant"


def read_variant(grids: dict[str, Grid]) -> str | None:
    """The "Variant" value of the workbook's "Prompt variant" sheet, if it has one."""
    for title, grid in grids.items():
        if _norm(title) != _norm(VARIANT_SHEET):
            continue
        for row in grid:
            if len(row) >= 2 and _norm(row[0]) == "variant" and row[1].strip():
                return row[1].strip()
        return "unnamed"  # the sheet is there, so the run is a variant, even without its name
    return None


def _header_map(header: list[str], layout: LayoutSpec) -> dict[int, str]:
    """Map grid column index -> template column letter.

    A header cell that is a bare template column letter ("A", "G") or one of the template's
    header names maps to that letter; anything else keeps its position. Only the template's own
    letters count, so a header such as "ID" or "IT" is a name, not a column letter.
    """
    by_name = {_norm(v): k for k, v in layout.columns.items()}
    mapping: dict[int, str] = {}
    for i, h in enumerate(header):
        stripped = h.strip()
        if stripped in layout.columns:
            mapping[i] = stripped
        elif _norm(stripped) in by_name:
            mapping[i] = by_name[_norm(stripped)]
        else:
            mapping[i] = column_letter(i)
    return mapping


def _header_index(grid: Grid, layout: LayoutSpec) -> int:
    """The row that looks most like the template header (title rows above it are common)."""
    wanted = {_norm(value) for value in layout.columns.values()}
    default = layout.header_row - 1
    best, best_score = default, 0
    for i, row in enumerate(grid[:12]):
        score = 0
        for value in row:
            text = value.strip()
            if _norm(text) in wanted or text in layout.columns:
                score += 1
        if score > best_score:
            best, best_score = i, score
    return best if best_score >= 3 else default


def _table_sheet(grids: dict[str, Grid], layout: LayoutSpec) -> str:
    if layout.sheet in grids:
        return layout.sheet
    found = find_sheet(grids, [layout.sheet])
    if found:
        return found
    id_col = column_index_from_string(layout.outcome_id_column) - 1
    for title, grid in grids.items():
        if any(level_of(parse_outcome_id(cell(r, id_col))) for r in grid[: layout.header_row + 10]):
            return title
    raise TableError(f"no sheet named {layout.sheet!r} and no sheet with CSF outcome IDs")


def parse_rows(grid: Grid, sheet: str, layout: LayoutSpec) -> list[Row]:
    header_index = _header_index(grid, layout)
    header = grid[header_index] if header_index < len(grid) else []
    mapping = _header_map(header, layout)
    id_letter = layout.outcome_id_column
    text_letter = layout.outcome_text_column
    rows: list[Row] = []
    for offset, grid_row in enumerate(grid[header_index + 1 :], start=header_index + 2):
        cells = {mapping.get(i, column_letter(i)): v for i, v in enumerate(grid_row) if v}
        raw_id = cells.get(id_letter, "")
        if not raw_id:
            continue
        rows.append(
            Row(
                outcome_id=parse_outcome_id(raw_id),
                outcome_text=cells.get(text_letter, ""),
                sheet=sheet,
                row=offset,
                cells=cells,
            )
        )
    return rows


def _compiled(citations: CitationsSpec) -> list[re.Pattern[str]]:
    return [re.compile(p) for _, p in sorted(citations.patterns.items())]


# A key the analysis made up outside the citation patterns: capitals first ("SPEC", "RR",
# "HB-IR"), optionally followed by a section ("SPEC §2.3").
_OTHER_KEY = re.compile(r"(?P<id>[A-Z][A-Z0-9]*(?:[-&][A-Za-z0-9]+)*)(?:\s*§\s*\S+)?")
# Header words that look like a key ("ID" over a column of keys).
_HEADER_KEYS = {"ID", "IDS", "KEY", "REF", "NO", "NR", "TYPE", "SOURCE"}


def parse_register(grid: Grid, citations: CitationsSpec) -> list[RegisterEntry]:
    """Rows whose first non-empty cell starts with a citation ID become register entries. With
    ``citations.register_keys``, a row whose first cell is another key ("SPEC", "RR") followed
    by a description becomes one too."""
    patterns = _compiled(citations)
    entries: list[RegisterEntry] = []
    for n, grid_row in enumerate(grid, start=1):
        values = [v for v in grid_row if v]
        if not values:
            continue
        first = values[0]
        for rx in patterns:
            m = rx.match(first)
            if m and (m.end() == len(first) or not first[m.end()].isalnum()):
                rest = first[m.end() :].strip(" :—–-|\n")
                title = " ".join([rest, *values[1:]]).strip()
                entries.append(RegisterEntry(id=m.group("id"), title=title, row=n))
                break
        else:
            m = _OTHER_KEY.fullmatch(first) if citations.register_keys is not None else None
            if m and len(values) >= 2 and m.group("id") not in _HEADER_KEYS:
                title = " ".join(values[1:]).strip()
                entries.append(RegisterEntry(id=m.group("id"), title=title, row=n))
    return entries


def parse_assumptions(grid: Grid) -> list[AssumptionEntry]:
    entries: list[AssumptionEntry] = []
    for n, grid_row in enumerate(grid, start=1):
        values = [v for v in grid_row if v]
        if not values:
            continue
        oid = parse_outcome_id(values[0])
        if level_of(oid):
            entries.append(AssumptionEntry(outcome_id=oid, text=" | ".join(values[1:]), row=n))
    return entries


def grid_text(grid: Grid) -> str:
    """A sheet as plain text: one line per non-empty row, cells joined by " | "."""
    lines = [" | ".join(v for v in row if v) for row in grid]
    return "\n".join(line for line in lines if line)


def load_analysis(
    file: InputFile,
    layout: LayoutSpec,
    citations: CitationsSpec,
    register_file: InputFile | None = None,
    assumptions_file: InputFile | None = None,
) -> Analysis:
    grids = read_grids(file)
    sheet = _table_sheet(grids, layout)
    rows = parse_rows(grids[sheet], sheet, layout)

    sections: dict[str, Section] = {}
    register: list[RegisterEntry] | None = None
    register_sheet: str | None = None
    register_grid: Grid = []
    if register_file is not None:
        register_sheet = register_file.name
        register_grid = next(iter(read_grids(register_file).values()))
    elif layout.source_register is not None:
        register_sheet = find_sheet(grids, layout.source_register.names)
        if register_sheet:
            register_grid = grids[register_sheet]
    if register_sheet is not None:
        register = parse_register(register_grid, citations)
    if layout.source_register is not None:
        sections["register"] = Section(
            name="register",
            sheet=register_sheet or layout.source_register.names[0],
            present=register_sheet is not None,
            text=grid_text(register_grid),
        )

    assumptions: list[AssumptionEntry] | None = None
    assumptions_sheet: str | None = None
    assumptions_grid: Grid = []
    if assumptions_file is not None:
        assumptions_sheet = assumptions_file.name
        assumptions_grid = next(iter(read_grids(assumptions_file).values()))
    elif layout.assumptions is not None:
        assumptions_sheet = find_sheet(grids, layout.assumptions.names)
        if assumptions_sheet:
            assumptions_grid = grids[assumptions_sheet]
    if assumptions_sheet is not None:
        assumptions = parse_assumptions(assumptions_grid)
    if layout.assumptions is not None:
        sections["assumptions"] = Section(
            name="assumptions",
            sheet=assumptions_sheet or layout.assumptions.names[0],
            present=assumptions_sheet is not None,
            text=grid_text(assumptions_grid),
        )

    if layout.verification is not None:
        ver = find_sheet(grids, layout.verification.names)
        sections["verification"] = Section(
            name="verification",
            sheet=ver or layout.verification.names[0],
            present=ver is not None,
            text=grid_text(grids[ver]) if ver else "",
        )

    return Analysis(
        name=file.name,
        sha256=file.sha256,
        sheet=sheet,
        rows=rows,
        source_register=register,
        source_register_sheet=register_sheet,
        assumptions=assumptions,
        assumptions_sheet=assumptions_sheet,
        sections=sections,
        variant=read_variant(grids),
    )
