"""A cell whose only citations are of certain kinds carries a marker (for example a note saying
it rests on written procedure rather than on an observed practice)."""

from __future__ import annotations

from typing import Any

from pydantic import Field

from csf_verify.checks.context import CheckContext, LevelParams, split_prefix
from csf_verify.models import Finding


class P(LevelParams):
    """``column``: the cell. ``marker``: the literal text required. ``citation_kinds_only``:
    the rule applies when every citation in the cell is one of these kinds. ``skip_prefixes``:
    cells starting with these prefixes are exempt."""

    column: str
    marker: str
    citation_kinds_only: list[str]
    skip_prefixes: list[str] = Field(default_factory=list)


def check(ctx: CheckContext, params: dict[str, Any]) -> list[Finding]:
    p = P.model_validate(params)
    out: list[Finding] = []
    for row in ctx.rows(p.level):
        text = row.cell(p.column)
        if not text or p.marker.lower() in text.lower():
            continue
        if p.skip_prefixes and split_prefix(text, p.skip_prefixes)[0] is not None:
            continue
        kinds = {c.kind for c in ctx.citations_in(text, p.column, row.row)}
        if kinds and kinds <= set(p.citation_kinds_only):
            out.append(
                ctx.finding(
                    ctx.at(row, p.column),
                    f"Column {p.column} for {row.outcome_id} cites only "
                    f"{', '.join(sorted(kinds))} sources but lacks '{p.marker}'.",
                    evidence=text,
                )
            )
    return out
