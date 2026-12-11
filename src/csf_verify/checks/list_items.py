"""A cell is a short list (for example role titles separated by commas), not prose."""

from __future__ import annotations

import re
from typing import Any

from pydantic import Field

from csf_verify.checks.context import CheckContext, LevelParams
from csf_verify.checks.text_pattern import Pattern
from csf_verify.models import Finding


class P(LevelParams):
    """``columns``: cells to read. ``separator``: what separates items (default a comma).
    ``max_words``: the most words one item may have. ``forbid``: patterns no item may match,
    each with a label completing "... has an item that <label>". ``noun``: what an item is,
    for messages."""

    columns: list[str]
    separator: str = ","
    max_words: int = 6
    forbid: list[Pattern] = Field(default_factory=list)
    noun: str = "item"


def check(ctx: CheckContext, params: dict[str, Any]) -> list[Finding]:
    p = P.model_validate(params)
    forbidden = [(re.compile(x.pattern), x.label) for x in p.forbid]
    out: list[Finding] = []
    for row in ctx.rows(p.level):
        for col in p.columns:
            text = row.cell(col)
            items = [i.strip() for i in text.split(p.separator) if i.strip()]
            long = next((i for i in items if len(i.split()) > p.max_words), None)
            if long is not None:
                out.append(
                    ctx.finding(
                        ctx.at(row, col),
                        f"Column {col} for {row.outcome_id} has a {p.noun} of "
                        f"{len(long.split())} words ('{' '.join(long.split()[:8])}…'); expected "
                        f"short {p.noun}s separated by '{p.separator}'.",
                        evidence=text,
                        discriminator="words",
                    )
                )
            for rx, label in forbidden:
                if any(rx.search(i) for i in items):
                    out.append(
                        ctx.finding(
                            ctx.at(row, col),
                            f"Column {col} for {row.outcome_id} has a {p.noun} that {label}.",
                            evidence=text,
                            discriminator=f"forbid:{label}",
                        )
                    )
    return out
