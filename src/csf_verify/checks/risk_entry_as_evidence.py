"""An open risk register entry is not cited as evidence that a control is in place."""

from __future__ import annotations

import re
from typing import Any

from pydantic import Field

from csf_verify.checks.context import CheckContext, LevelParams, Missing, split_prefix
from csf_verify.loaders.records import field
from csf_verify.models import Finding, Record


class P(LevelParams):
    """``column``: the practice cell. ``citation_kind``: the citation kind that names risk
    register entries. ``open_statuses``: risk statuses that mean the risk is not yet treated.
    ``forbidden_prefixes``: ratings that claim a working control. ``all_prefixes``: every
    prefix the column may use. ``exempt_outcomes``: outcomes whose subject is the recording
    or assessment of risks themselves, where citing a register entry shows that the risk was
    recorded rather than that a control works."""

    column: str
    citation_kind: str = "risk"
    open_statuses: list[str]
    forbidden_prefixes: list[str]
    all_prefixes: list[str] = Field(default_factory=list)
    exempt_outcomes: list[str] = Field(default_factory=list)


def _lookup(ctx: CheckContext, target: str) -> Record | None:
    if not ctx.risk_register:
        return None
    ids = ctx.org.risk_register.id_columns
    by_id = {field(r, ids): r for r in ctx.risk_register if field(r, ids)}
    if target in by_id:
        return by_id[target]
    for entry in ctx.analysis.source_register or []:
        if entry.id != target:
            continue
        for rid, record in sorted(by_id.items()):
            if re.search(rf"(?<![\w-]){re.escape(rid)}(?![\w-])", entry.title):
                return record
    return None


def check(ctx: CheckContext, params: dict[str, Any]) -> list[Finding]:
    p = P.model_validate(params)
    if not ctx.risk_register:
        return []
    open_statuses = {s.lower() for s in p.open_statuses}
    out: list[Finding] = []
    exempt = set(p.exempt_outcomes)
    for row in ctx.rows(p.level):
        if row.outcome_id in exempt:
            continue
        text = row.cell(p.column)
        prefix = split_prefix(text, p.all_prefixes or p.forbidden_prefixes)[0]
        if prefix not in p.forbidden_prefixes:
            continue
        for c in ctx.citations_in(text, p.column, row.row):
            if c.kind != p.citation_kind:
                continue
            record = _lookup(ctx, c.target_id)
            if record is None:
                continue
            status = field(record, ctx.org.risk_register.status_columns)
            if status.strip().lower() in open_statuses:
                out.append(
                    ctx.finding(
                        ctx.at(row, p.column),
                        f"{row.outcome_id} is rated {prefix} citing {c.target_id}, a risk entry "
                        f"with status '{status}'; an open risk corroborates a gap, not a control.",
                        evidence=text,
                        discriminator=c.target_id,
                    )
                )
    return out


def needs(ctx: CheckContext, params: dict[str, Any]) -> list[Missing]:
    return [] if ctx.risk_register else [Missing(input="--risk-register")]
