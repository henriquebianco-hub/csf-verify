"""A cell with a given prefix must, or must not, contain certain things.

Use it for definitions of a rating: a rating that requires corroboration should cite a
practitioner source, a rating meaning "no evidence" should not say the sources were silent,
and so on. Each condition is optional; a rule normally sets one.
"""

from __future__ import annotations

import re
from typing import Any

from pydantic import Field

from csf_verify.checks.context import CheckContext, LevelParams, split_prefix
from csf_verify.models import Finding


class P(LevelParams):
    """``column`` and ``prefixes``: which cells the rule applies to. ``all_prefixes``: every
    prefix the column may use (to split the prefix off). ``forbid_contains``: literal text the
    cell must not contain. ``require_citation_kinds``: at least one citation of one of these
    kinds. ``forbid_text_patterns``: regular expressions the text after the prefix must not
    match. ``forbid_citations``: the text must cite nothing. ``text_column``: apply the
    conditions to this column instead of ``column`` (for example a status in one column and its
    evidence in another). ``reason``: a short clause appended to the message, explaining the
    definition."""

    column: str
    prefixes: list[str]
    all_prefixes: list[str] = Field(default_factory=list)
    forbid_contains: list[str] = Field(default_factory=list)
    require_citation_kinds: list[str] = Field(default_factory=list)
    forbid_text_patterns: list[str] = Field(default_factory=list)
    forbid_citations: bool = False
    text_column: str = ""
    reason: str = ""


def check(ctx: CheckContext, params: dict[str, Any]) -> list[Finding]:
    p = P.model_validate(params)
    patterns = [re.compile(x) for x in p.forbid_text_patterns]
    out: list[Finding] = []
    for row in ctx.rows(p.level):
        text = row.cell(p.column)
        prefix, rest = split_prefix(text, p.all_prefixes or p.prefixes)
        if prefix not in p.prefixes:
            continue
        col = p.text_column or p.column
        if p.text_column:
            text = rest = row.cell(col)
        loc = ctx.at(row, col)
        tail = f" {p.reason}" if p.reason else ""
        for literal in p.forbid_contains:
            if literal.lower() in text.lower():
                out.append(
                    ctx.finding(
                        loc,
                        f"{row.outcome_id} is rated {prefix} but says '{literal}'.{tail}",
                        evidence=text,
                        discriminator=f"contains:{literal}",
                    )
                )
        if p.require_citation_kinds:
            kinds = {c.kind for c in ctx.citations_in(text, col, row.row)}
            if not kinds & set(p.require_citation_kinds):
                wanted = " or ".join(p.require_citation_kinds)
                article = "an" if wanted[:1].lower() in "aeiou" else "a"
                out.append(
                    ctx.finding(
                        loc,
                        f"{row.outcome_id} is rated {prefix} without {article} {wanted} "
                        f"citation.{tail}",
                        evidence=text,
                        discriminator="kinds",
                    )
                )
        if p.forbid_citations:
            cited = ctx.citations_in(text, col, row.row)
            if cited:
                listed = ", ".join(dict.fromkeys(c.raw for c in cited))
                out.append(
                    ctx.finding(
                        loc,
                        f"{row.outcome_id} is rated {prefix} but cites {listed}.{tail}",
                        evidence=text,
                        discriminator="citations",
                    )
                )
        for rx in patterns:
            m = rx.search(rest)
            if m:
                out.append(
                    ctx.finding(
                        loc,
                        f"{row.outcome_id} is rated {prefix} but says '{m.group(0)}'.{tail}",
                        evidence=text,
                        discriminator="pattern",
                    )
                )
                break  # one finding per cell is enough
    return out
