"""Heuristic: cells avoid language the use case puts out of scope (for example maturity
scores or remediation advice in a current-state analysis)."""

from __future__ import annotations

import re
from typing import Any

from pydantic import Field

from csf_verify.checks.context import CheckContext, LevelParams, Params
from csf_verify.models import Finding, Location


class Term(Params):
    pattern: str
    label: str


class P(LevelParams):
    """``columns``: cells to scan. ``sections``: parts of the analysis outside the table to
    scan as well (for example a written report's summary). ``terms``: regular expressions with
    a label naming what they detect. Matching is case-insensitive."""

    columns: list[str] = Field(default_factory=list)
    sections: list[str] = Field(default_factory=list)
    terms: list[Term]


def _excerpt(text: str, start: int, end: int) -> str:
    """The sentence around a match, so a long section is not quoted whole."""
    left = max(text.rfind(".", 0, start), text.rfind("\n", 0, start)) + 1
    right_dot, right_nl = text.find(".", end), text.find("\n", end)
    right = min(
        x
        for x in (
            right_dot + 1 if right_dot >= 0 else len(text),
            right_nl if right_nl >= 0 else len(text),
        )
    )
    return text[left:right].strip()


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
                            f"{ctx.where(col)} for {row.outcome_id} reads like {label} "
                            f"('{m.group(0)}'), which this use case leaves out.",
                            evidence=text,
                            discriminator=label,
                        )
                    )
    for name in p.sections:
        section = ctx.analysis.sections.get(name)
        if section is None or not section.present:
            continue
        for rx, label in compiled:
            m = rx.search(section.text)
            if m:
                out.append(
                    ctx.finding(
                        Location(sheet=section.sheet),
                        f"Section '{section.sheet}' reads like {label} ('{m.group(0)}'), which "
                        "this use case leaves out.",
                        evidence=_excerpt(section.text, m.start(), m.end()),
                        discriminator=label,
                    )
                )
    return out
