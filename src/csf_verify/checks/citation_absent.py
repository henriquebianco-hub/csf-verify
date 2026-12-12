"""A cell holds no citations, because the use case puts them in another column."""

from __future__ import annotations

from typing import Any

from pydantic import Field

from csf_verify.checks.context import CheckContext, LevelParams, Missing, citation_keys_missing
from csf_verify.models import Finding


class P(LevelParams):
    """``columns``: cells that must not cite. ``kinds``: citation kinds to look for (default:
    every kind the run declares). ``reason``: a short clause appended to the message, naming
    where citations belong."""

    columns: list[str]
    kinds: list[str] = Field(default_factory=list)
    reason: str = ""


def needs(ctx: CheckContext, params: dict[str, Any]) -> list[Missing]:
    return citation_keys_missing(ctx, params.get("kinds"))


def check(ctx: CheckContext, params: dict[str, Any]) -> list[Finding]:
    p = P.model_validate(params)
    tail = f" {p.reason}" if p.reason else ""
    out: list[Finding] = []
    for row in ctx.rows(p.level):
        for col in p.columns:
            text = row.cell(col)
            found = [
                c for c in ctx.citations_in(text, col, row.row) if not p.kinds or c.kind in p.kinds
            ]
            if found:
                listed = ", ".join(dict.fromkeys(c.raw for c in found))
                out.append(
                    ctx.finding(
                        ctx.at(row, col),
                        f"{ctx.where(col)} for {row.outcome_id} contains citations "
                        f"({listed}).{tail}",
                        evidence=text,
                    )
                )
    return out
