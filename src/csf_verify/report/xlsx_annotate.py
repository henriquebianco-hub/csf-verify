"""The annotated workbook: a copy of the analysis with the findings written into it.

The input is never modified: this reads the analysis bytes and returns the bytes of a new
workbook. Every cell a finding points to is filled by its most severe finding, and on the
analysis table a "csf-verify findings" column after the last used column lists each row's
findings. A "csf-verify findings" sheet lists every finding, including those with no cell (a
missing row or sheet). Output is deterministic: fixed ZIP timestamps and document dates.

A CSV analysis becomes a one-sheet workbook. An .xlsm keeps its cells but not its macros.
"""

from __future__ import annotations

import datetime as dt
import io
import re
import zipfile
from collections import defaultdict
from typing import Any

import openpyxl
from openpyxl.cell.cell import Cell
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.utils import column_index_from_string, get_column_letter
from openpyxl.worksheet.worksheet import Worksheet

from csf_verify.loaders import InputFile
from csf_verify.loaders.tabular import read_grids
from csf_verify.models import SEVERITY_RANK, Finding, FindingsReport
from csf_verify.report.html.charts import FILL
from csf_verify.report.view import (
    DISCLAIMER,
    LAYER_LABEL,
    NOT_RUN_INTRO,
    QUALIFIED_REVIEW_QUOTE,
    QUALIFIED_REVIEW_SOURCE,
    SEVERITY_LABEL,
    SEVERITY_SYMBOL,
    not_run_text,
)

FINDINGS_HEADER = "csf-verify findings"
LIST_SHEET = "csf-verify findings"
LIST_COLUMNS = (
    ("Finding ID", 14),
    ("Severity", 12),
    ("Layer", 28),
    ("Rule", 42),
    ("Rule title", 48),
    ("Sheet", 26),
    ("Cell", 8),
    ("Outcome", 11),
    ("Message", 70),
    ("Source", 50),
    ("Quote", 60),
    ("Cell text", 60),
)
FIXED_DATE = (1980, 1, 1, 0, 0, 0)


def annotated_name(analysis_name: str) -> str:
    stem = analysis_name.rsplit(".", 1)[0] if "." in analysis_name else analysis_name
    return f"{stem}.annotated.xlsx"


def _text(cell: Cell, value: str) -> None:
    """Write text that stays text: a value starting with "=" is never stored as a formula."""
    cell.value = value
    cell.data_type = "s"


def _fill(severity: str) -> PatternFill:
    color = FILL[severity].lstrip("#")
    return PatternFill(fill_type="solid", start_color=color, end_color=color)


def _load(analysis: InputFile) -> openpyxl.Workbook:
    if analysis.suffix in (".xlsx", ".xlsm"):
        return openpyxl.load_workbook(io.BytesIO(analysis.data))
    wb = openpyxl.Workbook()
    ws = wb.active
    assert ws is not None
    for title, grid in read_grids(analysis).items():
        ws.title = title[:31]
        for r, row in enumerate(grid, start=1):
            for c, value in enumerate(row, start=1):
                if value:
                    _text(ws.cell(row=r, column=c), value)
    return wb


def _line(f: Finding) -> str:
    label = LAYER_LABEL[f.layer]
    layer = f" ({label})" if f.layer != "baseline" else ""
    return (
        f"{SEVERITY_SYMBOL[f.severity]} {SEVERITY_LABEL[f.severity]}{layer}: {f.message} "
        f"[{f.rule_id}, finding {f.id}]"
    )


def _annotate_sheet(ws: Worksheet, findings: list[Finding], findings_column: bool) -> None:
    by_row: dict[int, list[Finding]] = defaultdict(list)
    by_cell: dict[tuple[int, int], str] = {}
    for f in findings:
        row = f.location.row
        if not row:
            continue
        by_row[row].append(f)
        if f.location.column:
            key = (row, column_index_from_string(f.location.column))
            worst = by_cell.get(key)
            if worst is None or SEVERITY_RANK[f.severity] < SEVERITY_RANK[worst]:
                by_cell[key] = f.severity
    for (row, col), severity in sorted(by_cell.items()):
        ws.cell(row=row, column=col).fill = _fill(severity)
    if not by_row or not findings_column:
        return
    col = (ws.max_column or 0) + 1
    header = ws.cell(row=1, column=col)
    if header.value in (None, ""):
        _text(header, FINDINGS_HEADER)
        header.font = Font(bold=True)
    wrap = Alignment(wrap_text=True, vertical="top")
    for row, items in sorted(by_row.items()):
        cell = ws.cell(row=row, column=col)
        _text(cell, "\n".join(_line(f) for f in items))
        cell.alignment = wrap
        cell.fill = _fill(min((f.severity for f in items), key=SEVERITY_RANK.__getitem__))
    ws.column_dimensions[get_column_letter(col)].width = 70


def _list_sheet(wb: openpyxl.Workbook, report: FindingsReport) -> None:
    name = LIST_SHEET
    n = 2
    while name in wb.sheetnames:
        name = f"{LIST_SHEET} ({n})"
        n += 1
    ws = wb.create_sheet(name)
    for c, (title, width) in enumerate(LIST_COLUMNS, start=1):
        cell = ws.cell(row=1, column=c)
        _text(cell, title)
        cell.font = Font(bold=True)
        ws.column_dimensions[get_column_letter(c)].width = width
    wrap = Alignment(wrap_text=True, vertical="top")
    for r, f in enumerate(report.findings, start=2):
        loc = f.location
        src = f.rule_source
        rule = report.rules.get(f.rule_id)
        values: list[Any] = [
            f.id,
            f"{SEVERITY_SYMBOL[f.severity]} {SEVERITY_LABEL[f.severity]}",
            LAYER_LABEL[f.layer],
            f.rule_id,
            rule.title if rule else "",
            loc.sheet or "",
            loc.cell or "",
            loc.outcome_id or "",
            f.message,
            f"{src.document}, {src.locator}" if src.locator else src.document,
            src.quote,
            f.evidence,
        ]
        for c, value in enumerate(values, start=1):
            cell = ws.cell(row=r, column=c)
            _text(cell, str(value))
            cell.alignment = wrap
        ws.cell(row=r, column=2).fill = _fill(f.severity)
    end = len(report.findings) + 1
    ws.auto_filter.ref = f"A1:{get_column_letter(len(LIST_COLUMNS))}{end}"
    ws.freeze_panes = "A2"
    notes = [
        f"{QUALIFIED_REVIEW_QUOTE} ({QUALIFIED_REVIEW_SOURCE})",
        DISCLAIMER,
        f"Written by {report.run.tool} {report.run.tool_version}; profiles: "
        + ", ".join(f"{p.id} {p.version}" for p in report.run.profiles)
        + ".",
        *report.run.notices,
    ]
    if report.run.not_run:
        notes.append(NOT_RUN_INTRO)
        notes += [f"{item.rule_id}: {not_run_text(item)}" for item in report.run.not_run]
    for i, note in enumerate(notes, start=end + 2):
        _text(ws.cell(row=i, column=1), note)


def _deterministic(data: bytes, date: tuple[int, int, int, int, int, int]) -> bytes:
    stamp = "{:04d}-{:02d}-{:02d}T{:02d}:{:02d}:{:02d}Z".format(*date)
    src = zipfile.ZipFile(io.BytesIO(data))
    out = io.BytesIO()
    with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as dst:
        for info in sorted(src.infolist(), key=lambda i: i.filename):
            body = src.read(info.filename)
            if info.filename == "docProps/core.xml":
                text = body.decode("utf-8")
                for tag in ("created", "modified"):
                    text = re.sub(
                        rf"<dcterms:{tag}([^>]*)>[^<]*</dcterms:{tag}>",
                        rf"<dcterms:{tag}\1>{stamp}</dcterms:{tag}>",
                        text,
                    )
                body = text.encode("utf-8")
            zi = zipfile.ZipInfo(info.filename, date_time=date)
            zi.compress_type = zipfile.ZIP_DEFLATED
            dst.writestr(zi, body)
    return out.getvalue()


def annotate(report: FindingsReport, analysis: InputFile) -> bytes:
    """Return the annotated copy of ``analysis`` as XLSX bytes."""
    expected = next((i for i in report.run.inputs if i.role == "analysis"), None)
    if expected is not None and expected.sha256 != analysis.sha256:
        raise ValueError(
            f"{analysis.name} is not the analysis these findings were made from "
            f"(expected SHA256 {expected.sha256})"
        )
    wb = _load(analysis)
    table = report.run.analysis.sheet
    for name in list(wb.sheetnames):
        here = [f for f in report.findings if f.location.sheet == name]
        if here:
            _annotate_sheet(wb[name], here, findings_column=name == table)
    _list_sheet(wb, report)
    date = FIXED_DATE
    if report.run.source_date_epoch is not None:
        t = dt.datetime.fromtimestamp(report.run.source_date_epoch, tz=dt.UTC)
        date = (max(t.year, 1980), t.month, t.day, t.hour, t.minute, t.second)
    buf = io.BytesIO()
    wb.save(buf)
    return _deterministic(buf.getvalue(), date)
