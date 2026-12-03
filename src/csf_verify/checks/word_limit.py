"""A cell stays within a word limit."""

from __future__ import annotations

import re
from typing import Any

from pydantic import Field

from csf_verify.checks.context import CheckContext, LevelParams, split_prefix
from csf_verify.models import Finding


class P(LevelParams):
    """``columns`` and ``max_words``. ``strip_prefixes``: a leading prefix not counted.
    ``strip_patterns``: regular expressions removed before counting (for example bracketed
    citations or a fixed marker)."""

    columns: list[str]
    max_words: int
    strip_prefixes: list[str] = Field(default_factory=list)
    strip_patterns: list[str] = Field(default_factory=list)


def count_words(text: str, prefixes: list[str], patterns: list[re.Pattern[str]]) -> int:
    if prefixes:
        prefix, rest = split_prefix(text, prefixes)
        if prefix is not None:
            text = rest
    for rx in patterns:
        text = rx.sub(" ", text)
    return len(re.findall(r"[^\s—–]+", text))


def check(ctx: CheckContext, params: dict[str, Any]) -> list[Finding]:
    p = P.model_validate(params)
    patterns = [re.compile(x) for x in p.strip_patterns]
    out: list[Finding] = []
    for row in ctx.rows(p.level):
        for col in p.columns:
            text = row.cell(col)
            n = count_words(text, p.strip_prefixes, patterns)
            if n > p.max_words:
                out.append(
                    ctx.finding(
                        ctx.at(row, col),
                        f"Column {col} for {row.outcome_id} has {n} words; the limit is "
                        f"{p.max_words}.",
                        evidence=text,
                    )
                )
    return out
