"""Rows flagged in the table also appear in a companion list (for example every row rated
"sources silent" appears in the assumptions table)."""

from __future__ import annotations

from typing import Any

from pydantic import Field

from csf_verify.checks.context import CheckContext, LevelParams, split_prefix
from csf_verify.models import Finding


class P(LevelParams):
    """``column``: the cell to read. ``prefixes``: rows whose cell starts with one of these
    must be listed. ``markers``: rows whose cell contains one of these must be listed.
    ``all_prefixes``: every prefix the column may use. ``section``: the companion list
    (assumptions). ``label``: how the message names it."""

    column: str
    prefixes: list[str] = Field(default_factory=list)
    markers: list[str] = Field(default_factory=list)
    all_prefixes: list[str] = Field(default_factory=list)
    section: str = "assumptions"
    label: str = "assumptions table"


def check(ctx: CheckContext, params: dict[str, Any]) -> list[Finding]:
    p = P.model_validate(params)
    if p.section != "assumptions" or ctx.analysis.assumptions is None:
        return []
    listed = {e.outcome_id for e in ctx.analysis.assumptions}
    out: list[Finding] = []
    for row in ctx.rows(p.level):
        text = row.cell(p.column)
        prefix = split_prefix(text, p.all_prefixes or p.prefixes)[0]
        reasons = []
        if prefix is not None and prefix in p.prefixes:
            reasons.append(f"rated {prefix}")
        reasons += [f"marked '{m}'" for m in p.markers if m.lower() in text.lower()]
        if reasons and row.outcome_id not in listed:
            out.append(
                ctx.finding(
                    ctx.at(row, p.column),
                    f"{row.outcome_id} is {' and '.join(reasons)} but is not in the {p.label}.",
                    evidence=text,
                )
            )
    return out
