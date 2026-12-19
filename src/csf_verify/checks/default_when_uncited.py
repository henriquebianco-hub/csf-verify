"""A row that cites no source of some kinds takes a default value unless another column
justifies a different one (for example `Low` priority where neither the requirements nor the
risk register speak to the outcome)."""

from __future__ import annotations

from typing import Any

from csf_verify.checks.context import CheckContext, LevelParams, Missing, citation_keys_missing
from csf_verify.models import Finding


class P(LevelParams):
    """``column``: the cell holding the value. ``default``: the value expected when no citation
    of ``kinds`` is found in ``cite_column``. ``justify_column``: a cell that, when filled,
    justifies another value. ``label``: how the message names the kinds (for example
    "requirement or risk register entry")."""

    column: str
    default: str
    cite_column: str
    kinds: list[str]
    justify_column: str
    label: str = ""


def needs(ctx: CheckContext, params: dict[str, Any]) -> list[Missing]:
    return citation_keys_missing(ctx, params.get("kinds"))


def check(ctx: CheckContext, params: dict[str, Any]) -> list[Finding]:
    p = P.model_validate(params)
    if not ctx.citations.patterns:
        return []
    kinds = set(p.kinds)
    label = p.label or f"citation of kind {' or '.join(p.kinds)}"
    out: list[Finding] = []
    for row in ctx.rows(p.level):
        value = row.cell(p.column).strip()
        if not value or value.casefold() == p.default.casefold():
            continue
        if row.cell(p.justify_column).strip():
            continue
        cites = ctx.citations_in(row.cell(p.cite_column), p.cite_column, row.row)
        if any(c.kind in kinds for c in cites):
            continue
        out.append(
            ctx.finding(
                ctx.at(row, p.column),
                f"{ctx.where(p.column)} for {row.outcome_id} is {value}, but no {label} is "
                f"cited in {ctx.where(p.cite_column)} and {ctx.where(p.justify_column)} is "
                f"blank; it is {p.default} unless {ctx.where(p.justify_column)} justifies "
                "another value.",
                evidence=value,
            )
        )
    return out
