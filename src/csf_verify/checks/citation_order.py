"""Citations in a cell are listed in a set order of kinds (for example requirements first,
then policies, then risk entries)."""

from __future__ import annotations

from itertools import pairwise
from typing import Any

from csf_verify.checks.context import CheckContext, LevelParams, Missing, citation_keys_missing
from csf_verify.models import Finding


class P(LevelParams):
    """``column``: the cell to read. ``kind_order``: citation kinds in the order they must
    appear. Kinds not listed are ignored."""

    column: str
    kind_order: list[str]


def needs(ctx: CheckContext, params: dict[str, Any]) -> list[Missing]:
    return citation_keys_missing(ctx, params.get("kind_order"))


def check(ctx: CheckContext, params: dict[str, Any]) -> list[Finding]:
    p = P.model_validate(params)
    rank = {k: i for i, k in enumerate(p.kind_order)}
    out: list[Finding] = []
    for row in ctx.rows(p.level):
        text = row.cell(p.column)
        cites = [c for c in ctx.citations_in(text, p.column, row.row) if c.kind in rank]
        for prev, cur in pairwise(cites):
            if rank[cur.kind] < rank[prev.kind]:
                out.append(
                    ctx.finding(
                        ctx.at(row, p.column),
                        f"Column {p.column} for {row.outcome_id} lists {cur.raw} ({cur.kind}) "
                        f"after {prev.raw} ({prev.kind}); the order is "
                        f"{', '.join(p.kind_order)}.",
                        evidence=text,
                    )
                )
                break  # one finding per cell
    return out
