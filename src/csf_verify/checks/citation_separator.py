"""Citations in a cell are separated by a set character (for example a semicolon)."""

from __future__ import annotations

from itertools import pairwise
from typing import Any

from pydantic import Field

from csf_verify.checks.context import CheckContext, LevelParams, Missing, citation_keys_missing
from csf_verify.models import Finding


class P(LevelParams):
    """``column``: the cell to read. ``separator``: the character between two citations.
    ``same_kind_separators``: also accepted between two citations of the same kind (for
    example the comma in "HB AC-2, AC-6.5")."""

    column: str
    separator: str = ";"
    same_kind_separators: list[str] = Field(default_factory=list)


def needs(ctx: CheckContext, params: dict[str, Any]) -> list[Missing]:
    return citation_keys_missing(ctx)


def check(ctx: CheckContext, params: dict[str, Any]) -> list[Finding]:
    p = P.model_validate(params)
    if not ctx.citations.patterns:
        return []
    out: list[Finding] = []
    for row in ctx.rows(p.level):
        text = row.cell(p.column)
        cites = ctx.citations_in(text, p.column, row.row)
        pos = 0
        spans = []
        for c in cites:
            start = text.find(c.raw, pos)
            if start < 0:
                break
            spans.append((c, start, start + len(c.raw)))
            pos = start + len(c.raw)
        for (prev, _, prev_end), (cur, cur_start, _) in pairwise(spans):
            between = text[prev_end:cur_start]
            if p.separator in between:
                continue
            if prev.kind == cur.kind and any(s in between for s in p.same_kind_separators):
                continue
            shown = between.strip() or "a space"
            out.append(
                ctx.finding(
                    ctx.at(row, p.column),
                    f"{ctx.where(p.column)} for {row.outcome_id} separates {prev.raw} and "
                    f"{cur.raw} with '{shown}'; citations are separated by '{p.separator}'.",
                    evidence=text,
                )
            )
            break  # one finding per cell
    return out
