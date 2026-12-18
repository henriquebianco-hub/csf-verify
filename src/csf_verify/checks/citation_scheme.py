"""Every citation key follows the citation scheme: a key the analysis defined in its own source
register outside the profile's citation patterns is reported once per register
entry, at its first use."""

from __future__ import annotations

from typing import Any

from csf_verify.checks.context import CheckContext, LevelParams
from csf_verify.models import Finding


class P(LevelParams):
    """``columns``: cells whose citations are checked. ``scheme``: the keys the scheme allows, as
    the message names them."""

    columns: list[str]
    scheme: str


def check(ctx: CheckContext, params: dict[str, Any]) -> list[Finding]:
    p = P.model_validate(params)
    seen: set[str] = set()
    out: list[Finding] = []
    for row in ctx.rows(p.level):
        for col in p.columns:
            text = row.cell(col)
            for c in ctx.citations_in(text, col, row.row):
                if c.in_scheme or c.target_id in seen:
                    continue
                seen.add(c.target_id)
                out.append(
                    ctx.finding(
                        ctx.at(row, col),
                        f"{ctx.where(col)} for {row.outcome_id} cites {c.target_id}, a key the "
                        f"source register defines outside the {p.scheme} scheme. It is read as a "
                        "citation; later uses of it are not reported again.",
                        evidence=text,
                        discriminator=c.target_id,
                    )
                )
    return out
