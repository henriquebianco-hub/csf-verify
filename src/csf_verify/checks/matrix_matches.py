"""A written report's summary status table agrees with its body: one row per Category, in
order, with the status the Category's subsection gives."""

from __future__ import annotations

from typing import Any

from csf_verify.checks.context import CheckContext, Params, split_prefix
from csf_verify.models import Finding, Location


class P(Params):
    """``within``: the Core Categories the table must list (ID prefix, for example "GV").
    ``values``: the status vocabulary, used to compare statuses. ``column``: the status
    column. ``label``: how messages name the table."""

    within: str
    values: list[str]
    column: str = "S"
    label: str = "status matrix"


def _status(text: str, values: list[str]) -> str:
    prefix, _ = split_prefix(text, values)
    return prefix or " ".join(text.split()).lower()


def check(ctx: CheckContext, params: dict[str, Any]) -> list[Finding]:
    p = P.model_validate(params)
    matrix = ctx.analysis.matrix
    sheet = ctx.analysis.matrix_sheet
    if sheet is None:
        return []  # no matrix section: reported by section_present
    if not matrix:
        return [
            ctx.finding(
                Location(sheet=sheet),
                f"The {p.label} section has no table listing the {p.within} Categories.",
            )
        ]
    expected = [c for c in ctx.core.ids("category") if c.startswith(p.within)]
    body = {r.outcome_id: r for r in reversed(ctx.analysis.rows)}  # first subsection wins
    out: list[Finding] = []
    listed = [r.outcome_id for r in matrix]
    for oid in expected:
        if oid not in listed:
            out.append(
                ctx.finding(
                    Location(sheet=sheet, outcome_id=oid),
                    f"The {p.label} does not list {oid}.",
                    discriminator="missing",
                )
            )
    seen: set[str] = set()
    last = -1
    for r in matrix:
        loc = Location(sheet=sheet, row=r.row, column=p.column, outcome_id=r.outcome_id)
        if r.outcome_id not in expected:
            out.append(
                ctx.finding(
                    loc,
                    f"The {p.label} lists {r.outcome_id}, which is not a {p.within} Category.",
                    discriminator="extra",
                )
            )
            continue
        if r.outcome_id in seen:
            out.append(
                ctx.finding(
                    loc, f"The {p.label} lists {r.outcome_id} twice.", discriminator="duplicate"
                )
            )
            continue
        seen.add(r.outcome_id)
        i = expected.index(r.outcome_id)
        if i < last:
            out.append(
                ctx.finding(
                    loc,
                    f"The {p.label} lists {r.outcome_id} out of order; it should come before "
                    f"{expected[last]}.",
                    discriminator="order",
                )
            )
        last = max(last, i)
        row = body.get(r.outcome_id)
        if row is None:
            continue
        mine, theirs = r.cell(p.column), row.cell(p.column)
        if not mine.strip() or not theirs.strip():
            continue
        if _status(mine, p.values) != _status(theirs, p.values):
            out.append(
                ctx.finding(
                    loc,
                    f"The {p.label} gives {r.outcome_id} the status '{_status(mine, p.values)}', "
                    f"but its subsection ('{row.sheet}') says '{_status(theirs, p.values)}'.",
                    evidence=mine,
                    discriminator="status",
                )
            )
    return out
