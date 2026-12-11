"""The outcome text in the table matches the official CSF Core text."""

from __future__ import annotations

import re
from typing import Any

from csf_verify import fuzzy
from csf_verify.checks.context import CheckContext, Params
from csf_verify.models import Finding


class P(Params):
    """``column``: the column holding outcome text. ``threshold``: minimum similarity (0-100)
    between normalized texts."""

    column: str = "B"
    threshold: int = 90


def normalize(text: str) -> str:
    text = text.lower().replace("’", "'").replace("‘", "'")
    text = re.sub(r"[—–-]", "-", text)
    return " ".join(text.split()).rstrip(".")


def check(ctx: CheckContext, params: dict[str, Any]) -> list[Finding]:
    p = P.model_validate(params)
    out: list[Finding] = []
    for row in ctx.analysis.rows:
        element = ctx.core.get(row.outcome_id)
        text = row.cell(p.column)
        if element is None or not text:
            continue
        score = fuzzy.ratio(normalize(text), normalize(element.text))
        if score < p.threshold:
            out.append(
                ctx.finding(
                    ctx.at(row, p.column),
                    f"Outcome text for {row.outcome_id} differs from the CSF {ctx.core.version} "
                    f"Core text (similarity {round(score)}%).",
                    evidence=text,
                )
            )
    return out
