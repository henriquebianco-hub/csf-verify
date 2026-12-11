"""Rows flagged in the table also appear in a companion list (for example every row rated
"sources silent" appears in the assumptions table)."""

from __future__ import annotations

import re
from typing import Any, Literal

from pydantic import Field

from csf_verify.checks.context import CheckContext, LevelParams, split_prefix
from csf_verify.models import Finding


class P(LevelParams):
    """``column``: the cell to read. ``prefixes``: rows whose cell starts with one of these
    must be listed. ``markers``: rows whose cell contains one of these must be listed.
    ``all_prefixes``: every prefix the column may use. ``section``: the companion list
    (assumptions). ``label``: how the message names it. ``match``: ``entries`` looks for the
    outcome among the section's parsed rows (one outcome ID per row); ``text`` accepts the
    outcome ID anywhere in the section, for lists grouped under headings."""

    column: str
    prefixes: list[str] = Field(default_factory=list)
    markers: list[str] = Field(default_factory=list)
    all_prefixes: list[str] = Field(default_factory=list)
    section: str = "assumptions"
    label: str = "assumptions table"
    match: Literal["entries", "text"] = "entries"


def _mentions(text: str, outcome_id: str) -> bool:
    return re.search(rf"(?<![\w.-]){re.escape(outcome_id)}(?![\w-])", text) is not None


def check(ctx: CheckContext, params: dict[str, Any]) -> list[Finding]:
    p = P.model_validate(params)
    if p.match == "text":
        section = ctx.analysis.sections.get(p.section)
        if section is None or not section.present:
            return []  # a missing section is reported by section_present
        section_text = section.text

        def is_listed(oid: str) -> bool:
            return _mentions(section_text, oid)
    else:
        if p.section != "assumptions" or ctx.analysis.assumptions is None:
            return []
        entries = {e.outcome_id for e in ctx.analysis.assumptions}

        def is_listed(oid: str) -> bool:
            return oid in entries

    out: list[Finding] = []
    for row in ctx.rows(p.level):
        text = row.cell(p.column)
        prefix = split_prefix(text, p.all_prefixes or p.prefixes)[0]
        reasons = []
        if prefix is not None and prefix in p.prefixes:
            reasons.append(f"rated {prefix}")
        reasons += [f"marked '{m}'" for m in p.markers if m.lower() in text.lower()]
        if reasons and not is_listed(row.outcome_id):
            out.append(
                ctx.finding(
                    ctx.at(row, p.column),
                    f"{row.outcome_id} is {' and '.join(reasons)} but is not in the {p.label}.",
                    evidence=text,
                )
            )
    return out
