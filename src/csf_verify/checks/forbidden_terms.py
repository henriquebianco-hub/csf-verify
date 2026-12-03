"""Heuristic: cells avoid language the use case puts out of scope (for example maturity
scores or remediation advice in a current-state analysis)."""

from __future__ import annotations

import re
from typing import Any

from csf_verify.checks.context import CheckContext, LevelParams, Params
from csf_verify.models import Finding


class Term(Params):
    pattern: str
    label: str


class P(LevelParams):
    """``columns``: cells to scan. ``terms``: regular expressions with a label naming what
    they detect. Matching is case-insensitive."""

    columns: list[str]
    terms: list[Term]


def check(ctx: CheckContext, params: dict[str, Any]) -> list[Finding]:
    p = P.model_validate(params)
    compiled = [(re.compile(t.pattern, re.IGNORECASE), t.label) for t in p.terms]
    out: list[Finding] = []
    for row in ctx.rows(p.level):
        for col in p.columns:
            text = row.cell(col)
            for rx, label in compiled:
                m = rx.search(text)
                if m:
                    out.append(
                        ctx.finding(
                            ctx.at(row, col),
                            f"Column {col} for {row.outcome_id} reads like {label} "
                            f"('{m.group(0)}'), which this use case leaves out.",
                            evidence=text,
                            discriminator=label,
                        )
                    )
    return out
