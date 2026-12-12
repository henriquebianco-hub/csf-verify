"""Every citation ID resolves to an entry in the analysis's own source register."""

from __future__ import annotations

from typing import Any

from csf_verify.checks.context import CheckContext, LevelParams, Missing, citation_keys_missing
from csf_verify.models import Finding


class P(LevelParams):
    """``columns``: cells whose citations must resolve."""

    columns: list[str]


def needs(ctx: CheckContext, params: dict[str, Any]) -> list[Missing]:
    return citation_keys_missing(ctx)


def check(ctx: CheckContext, params: dict[str, Any]) -> list[Finding]:
    p = P.model_validate(params)
    known = ctx.register_ids()
    if known is None:
        return []  # a missing register is reported by section_present
    out: list[Finding] = []
    for row in ctx.rows(p.level):
        for col in p.columns:
            text = row.cell(col)
            seen: set[str] = set()
            for c in ctx.citations_in(text, col, row.row):
                if c.target_id in known or c.target_id in seen:
                    continue
                seen.add(c.target_id)
                out.append(
                    ctx.finding(
                        ctx.at(row, col),
                        f"Column {col} for {row.outcome_id} cites {c.target_id}, which is not "
                        "in the source register.",
                        evidence=text,
                        discriminator=c.target_id,
                    )
                )
    return out
