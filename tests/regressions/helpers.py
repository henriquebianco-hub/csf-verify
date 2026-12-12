"""Builders shared by the audit regression tests."""

from __future__ import annotations

import dataclasses
import shutil
from pathlib import Path
from typing import Any

import openpyxl
from openpyxl.workbook.workbook import Workbook
from openpyxl.worksheet.worksheet import Worksheet

from csf_verify.engine import RunInputs, RunResult, run
from csf_verify.examples import CLEAN_ANALYSIS, clean_example_inputs, example_dir
from csf_verify.loaders import InputFile
from csf_verify.models import Finding

SHEET = "Current and Target Profile"


def clean_analysis(use_case: str, out: Path) -> Path:
    """Copy the clean example analysis for ``use_case`` into ``out``."""
    source = example_dir() / CLEAN_ANALYSIS[use_case]
    target = out / f"analysis-{use_case}{source.suffix}"
    shutil.copy(source, target)
    return target


def inputs(use_case: str, analysis: Path) -> RunInputs:
    """The clean example's inputs with ``analysis`` substituted."""
    base = clean_example_inputs(use_case)
    return dataclasses.replace(base, analysis=InputFile.from_path(analysis))


def run_analysis(use_case: str, analysis: Path) -> RunResult:
    return run(inputs(use_case, analysis))


def sheet(path: Path, data_only: bool = False) -> tuple[Workbook, Worksheet]:
    wb = openpyxl.load_workbook(path, data_only=data_only)
    return wb, wb[SHEET]


def row_map(ws: Worksheet) -> dict[str, int]:
    """Outcome ID (stripped) -> worksheet row, first occurrence wins."""
    out: dict[str, int] = {}
    for r in range(2, ws.max_row + 1):
        value = ws.cell(r, 1).value
        if value:
            out.setdefault(str(value).strip(), r)
    return out


def set_cell(ws: Worksheet, outcome: str, column: str, value: Any) -> None:
    ws[f"{column}{row_map(ws)[outcome]}"] = value


def add_row(ws: Worksheet, **cells: Any) -> int:
    """Append a row, creating cells from ``A``, ``B``, ... keywords."""
    row = ws.max_row + 1
    for column, value in cells.items():
        ws[f"{column}{row}"] = value
    return row


def by_rule(findings: list[Finding], suffix: str) -> list[Finding]:
    return [f for f in findings if f.rule_id.endswith(suffix)]


def at(findings: list[Finding], outcome: str, column: str | None = None) -> list[Finding]:
    out = [f for f in findings if f.location.outcome_id == outcome]
    return [f for f in out if column is None or f.location.column == column]
