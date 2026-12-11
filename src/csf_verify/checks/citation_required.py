"""Every claim carries a citation ID."""

from __future__ import annotations

import re
from typing import Any

from pydantic import Field

from csf_verify.checks.context import CheckContext, LevelParams, split_prefix
from csf_verify.models import Finding


class P(LevelParams):
    """``columns``: cells that must cite. ``exempt_prefixes``: cells starting with these make
    no claim to cite (for example a rating meaning "sources silent"). ``exempt_patterns``:
    regular expressions marking a cell that states an absence rather than a claim."""

    columns: list[str]
    exempt_prefixes: list[str] = Field(default_factory=list)
    exempt_patterns: list[str] = Field(default_factory=list)


def check(ctx: CheckContext, params: dict[str, Any]) -> list[Finding]:
    p = P.model_validate(params)
    if not ctx.citations.patterns:
        return []  # no citation keys declared: reported by citation_kinds_declared
    exempt = [re.compile(x) for x in p.exempt_patterns]
    out: list[Finding] = []
    for row in ctx.rows(p.level):
        for col in p.columns:
            text = row.cell(col)
            if not text.strip():
                continue
            if p.exempt_prefixes and split_prefix(text, p.exempt_prefixes)[0] is not None:
                continue
            if any(rx.search(text) for rx in exempt):
                continue
            if not ctx.citations_in(text, col, row.row):
                out.append(
                    ctx.finding(
                        ctx.at(row, col),
                        f"Column {col} for {row.outcome_id} makes a claim with no citation ID.",
                        evidence=text,
                    )
                )
    return out
