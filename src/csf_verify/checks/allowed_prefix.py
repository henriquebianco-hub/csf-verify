"""A cell starts with one of a closed set of prefixes (for example a rating word)."""

from __future__ import annotations

import re
from typing import Any

from pydantic import Field

from csf_verify.checks.context import CheckContext, LevelParams, split_prefix
from csf_verify.models import Finding


class P(LevelParams):
    """``column``: the cell to check. ``values``: allowed prefixes, followed by a dash, colon
    or the end of the text. ``reason_required``: prefixes that need text after them (for
    example a reason, or the sentences a rating introduces)."""

    column: str
    values: list[str]
    reason_required: list[str] = Field(default_factory=list)


def check(ctx: CheckContext, params: dict[str, Any]) -> list[Finding]:
    p = P.model_validate(params)
    allowed = [*p.values, *[v for v in p.reason_required if v not in p.values]]
    out: list[Finding] = []
    for row in ctx.rows(p.level):
        text = row.cell(p.column)
        if not text.strip():
            continue  # blank cells are another rule's concern
        prefix, rest = split_prefix(text, allowed)
        if prefix is None:
            out.append(
                ctx.finding(
                    ctx.at(row, p.column),
                    f"{ctx.where(p.column)} for {row.outcome_id} does not start with one of: "
                    f"{', '.join(allowed)}." + _label_hint(text, allowed),
                    evidence=text,
                )
            )
        elif prefix in p.reason_required and not rest:
            out.append(
                ctx.finding(
                    ctx.at(row, p.column),
                    f"'{prefix}' in {ctx.where(p.column).lower()} for {row.outcome_id} "
                    "gives no reason or evidence after it.",
                    evidence=text,
                )
            )
    return out


_LABEL = re.compile(r"\s*([A-Z]{1,2})\s*:\s*")


def _label_hint(text: str, allowed: list[str]) -> str:
    """A model that copies a prompt's example ("H: Partial — ...") writes the column label into
    the cell; say so, since the rating after it is otherwise fine."""
    m = _LABEL.match(text)
    if m is None:
        return ""
    after, _ = split_prefix(text[m.end() :], allowed)
    if after is None:
        return ""
    return f" It starts with the label '{m.group(1)}:' before '{after}'."
