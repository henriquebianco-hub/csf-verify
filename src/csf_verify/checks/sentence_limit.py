"""A cell stays within a sentence limit."""

from __future__ import annotations

import re
from typing import Any

from pydantic import Field

from csf_verify.checks.context import CheckContext, LevelParams, split_prefix
from csf_verify.models import Finding

# A sentence ends at ".", "!" or "?" followed by a space and a capital letter (or an opening
# quote or bracket before one). A single capital letter before the full stop ("U.S. Army",
# "J. Smith") is an initial, not a sentence end; "2.1", "e.g. the" and "§4." never match.
_END = re.compile(r"(?<!\b[A-Z])[.!?]+[\"'”’)]?\s+(?=[\"'“‘(]?[A-Z])")


class P(LevelParams):
    """``columns`` and ``max_sentences``. ``strip_prefixes``: a leading prefix not counted.
    ``strip_patterns``: regular expressions removed before counting (for example bracketed
    citations or a fixed marker)."""

    columns: list[str]
    max_sentences: int
    strip_prefixes: list[str] = Field(default_factory=list)
    strip_patterns: list[str] = Field(default_factory=list)


def count_sentences(text: str, prefixes: list[str], patterns: list[re.Pattern[str]]) -> int:
    if prefixes:
        prefix, rest = split_prefix(text, prefixes)
        if prefix is not None:
            text = rest
    for rx in patterns:
        text = rx.sub(" ", text)
    text = " ".join(text.split())
    if not re.search(r"\w", text):
        return 0
    return len(_END.findall(text)) + 1


def check(ctx: CheckContext, params: dict[str, Any]) -> list[Finding]:
    p = P.model_validate(params)
    patterns = [re.compile(x) for x in p.strip_patterns]
    out: list[Finding] = []
    for row in ctx.rows(p.level):
        for col in p.columns:
            text = row.cell(col)
            n = count_sentences(text, p.strip_prefixes, patterns)
            if n > p.max_sentences:
                out.append(
                    ctx.finding(
                        ctx.at(row, col),
                        f"{ctx.where(col)} for {row.outcome_id} has {n} sentences; the limit is "
                        f"{p.max_sentences}.",
                        evidence=text,
                    )
                )
    return out
