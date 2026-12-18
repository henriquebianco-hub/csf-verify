"""Builders for small in-memory analyses and check contexts."""

from __future__ import annotations

import io
import zipfile
from pathlib import Path
from typing import Any

from csf_verify.checks import registry
from csf_verify.checks.context import CheckContext
from csf_verify.config import OrgConfig
from csf_verify.core import load_core
from csf_verify.loaders import InputFile
from csf_verify.models import (
    Analysis,
    AssumptionEntry,
    Finding,
    Record,
    RegisterEntry,
    Row,
    RuleSource,
    Section,
    Source,
)
from csf_verify.profiles import (
    CitationsSpec,
    LayoutSpec,
    ResolvedRule,
    RuleSpec,
    SourceSpec,
    load_profile,
)

SHEET = "Current and Target Profile"
UC2 = load_profile("sp1353-ipd.uc2")
assert UC2.layout is not None and UC2.citations is not None
LAYOUT = UC2.layout
CITATIONS = UC2.citations


def full_rows(overrides: dict[str, dict[str, str]] | None = None) -> list[Row]:
    """All 134 Core rows in order; subcategory rows get a valid G and H unless overridden."""
    overrides = overrides or {}
    rows = []
    for n, e in enumerate(load_core().elements, start=2):
        cells = {"A": e.id, "B": e.text}
        if e.level == "subcategory":
            cells["G"] = "Policy requires it [POL-A §1]."
            cells["H"] = "Strength — Staff confirm it works [INT-X]."
        cells.update(overrides.get(e.id, {}))
        cells = {k: v for k, v in cells.items() if v}
        rows.append(
            Row(outcome_id=e.id, outcome_text=cells.get("B", ""), sheet=SHEET, row=n, cells=cells)
        )
    return rows


def row(oid: str, n: int = 2, **cells: str) -> Row:
    return Row(outcome_id=oid, outcome_text="", sheet=SHEET, row=n, cells={"A": oid, **cells})


def analysis(
    rows: list[Row],
    register: list[str] | None = ("POL-A", "INT-X", "RR-01"),  # type: ignore[assignment]
    assumptions: list[str] | None = None,
    sections: dict[str, bool] | None = None,
) -> Analysis:
    secs = {
        name: Section(name=name, sheet=name.title(), present=present, text=name if present else "")
        for name, present in (sections or {}).items()
    }
    return Analysis(
        name="analysis.xlsx",
        sha256="0" * 64,
        sheet=SHEET,
        rows=rows,
        source_register=None
        if register is None
        else [RegisterEntry(id=i, title=f"Title of {i}", row=n) for n, i in enumerate(register, 2)],
        source_register_sheet="Source register",
        assumptions=None
        if assumptions is None
        else [AssumptionEntry(outcome_id=o, row=n) for n, o in enumerate(assumptions, 2)],
        assumptions_sheet="Assumptions",
        sections=secs,
    )


def ctx(
    a: Analysis,
    *,
    org: OrgConfig | None = None,
    org_register: list[RegisterEntry] | None = None,
    sources: list[Source] | None = None,
    records: dict[str, list[Record]] | None = None,
    risk_register: list[Record] | None = None,
    community_profile: InputFile | None = None,
    layout: LayoutSpec | None = None,
    citations: CitationsSpec | None = None,
    judge: Any = None,
) -> CheckContext:
    return CheckContext(
        core=load_core(),
        analysis=a,
        layout=layout or LAYOUT,
        citations=citations or CITATIONS,
        org=org or OrgConfig(),
        org_register=org_register,
        sources=sources,
        records=records or {},
        risk_register=risk_register,
        community_profile=community_profile,
        judge=judge,
    )


def run_check(c: CheckContext, check: str, params: dict[str, Any] | None = None) -> list[Finding]:
    fn, _ = registry.get(check)
    rule = ResolvedRule(
        spec=RuleSpec(
            id=f"test.uc2.{check.replace('_', '-')}",
            title="test rule",
            check=check,
            params=params or {},
            severity="error",
            source=SourceSpec(locator="test"),
        ),
        profile_id="test",
        layer="baseline",
        source=RuleSource(document="test document", locator="test"),
    )
    return fn(c.for_rule(rule), params or {})


def records(set_name: str, rows: list[dict[str, str]]) -> list[Record]:
    return [Record(set=set_name, fields=r, row=n) for n, r in enumerate(rows, start=2)]


def same_output(produced: Path, expected: Path) -> bool:
    """Byte-identical, except that a workbook is compared entry by entry: its contents and
    timestamps are fixed, but zlib builds differ between platforms (Windows), so the
    compressed bytes may too."""
    a, b = produced.read_bytes(), expected.read_bytes()
    if a == b or produced.suffix != ".xlsx":
        return a == b
    za, zb = zipfile.ZipFile(io.BytesIO(a)), zipfile.ZipFile(io.BytesIO(b))
    ia, ib = za.infolist(), zb.infolist()
    return [(i.filename, i.date_time) for i in ia] == [
        (i.filename, i.date_time) for i in ib
    ] and all(za.read(i.filename) == zb.read(i.filename) for i in ia)
