"""The table lists the declared set of outcomes, in Core order, with none added, dropped or
duplicated."""

from __future__ import annotations

from collections import Counter
from typing import Any

from csf_verify.checks.context import CheckContext, LevelParams
from csf_verify.core import level_of
from csf_verify.models import Finding, Location


class P(LevelParams):
    """``level``: which Core rows form the set (function, category, subcategory or all).
    ``order``: also require Core order."""

    order: bool = True
    within: str = ""  # only Core rows whose ID starts with this (for example "GV")
    item: str = "rows"  # what one entry is called in messages ("subsections" in a report)
    container: str = "the table"


def check(ctx: CheckContext, params: dict[str, Any]) -> list[Finding]:
    p = P.model_validate(params)
    expected = [oid for oid in ctx.core.ids(p.level) if oid.startswith(p.within)]
    index = {oid: i for i, oid in enumerate(expected)}
    noun = p.level if p.level != "all" else "outcome"
    noun = f"{p.within} {noun}" if p.within else noun
    rows = [
        r
        for r in ctx.analysis.rows
        if (p.level == "all" and level_of(r.outcome_id)) or level_of(r.outcome_id) == p.level
    ]
    col = ctx.layout.outcome_id_column if ctx.analysis.format == "workbook" else None
    out: list[Finding] = []

    counts = Counter(r.outcome_id for r in rows)
    seen: set[str] = set()
    for r in rows:
        if r.outcome_id in seen:
            out.append(
                ctx.finding(
                    ctx.at(r, col),
                    f"{r.outcome_id} appears {counts[r.outcome_id]} times; each {noun} must "
                    "appear once.",
                    evidence=r.cell(col) if col else "",
                )
            )
        seen.add(r.outcome_id)

    for r in rows:
        if r.outcome_id not in index:
            out.append(
                ctx.finding(
                    ctx.at(r, col),
                    f"{r.outcome_id} is not one of the {len(expected)} CSF {ctx.core.version} "
                    f"{noun} {p.item}; {p.item} may not be added.",
                    evidence=r.cell(col) if col else "",
                )
            )

    present = {r.outcome_id for r in rows}
    for oid in expected:
        if oid not in present:
            out.append(
                ctx.finding(
                    Location(sheet=ctx.analysis.sheet, outcome_id=oid),
                    f"{oid} is missing; {p.container} must list all {len(expected)} {noun} "
                    f"{p.item}.",
                )
            )

    if p.order:
        last = -1
        first_rows: dict[str, bool] = {}
        for r in rows:
            if r.outcome_id not in index or r.outcome_id in first_rows:
                continue
            first_rows[r.outcome_id] = True
            i = index[r.outcome_id]
            if i < last:
                out.append(
                    ctx.finding(
                        ctx.at(r, col),
                        f"{r.outcome_id} is out of Core order; it should come before "
                        f"{expected[last]}.",
                        evidence=r.cell(col) if col else "",
                    )
                )
            else:
                last = i
    return out
