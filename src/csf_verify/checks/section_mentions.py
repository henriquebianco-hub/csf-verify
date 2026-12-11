"""A part of the analysis outside the main table covers each required topic (for example the
lettered sections of a notes sheet)."""

from __future__ import annotations

import re
from typing import Any

from csf_verify.checks.context import CheckContext, Params
from csf_verify.checks.text_pattern import Pattern
from csf_verify.models import Finding, Location


class P(Params):
    """``section``: one of the sections the profile layout declares. ``label``: how the
    message names it. ``items``: patterns the section's text must match, each with a label
    completing "The <label> does not <item label>"."""

    section: str
    label: str
    items: list[Pattern]


def check(ctx: CheckContext, params: dict[str, Any]) -> list[Finding]:
    p = P.model_validate(params)
    section = ctx.analysis.sections.get(p.section)
    if section is None or not section.present:
        return []  # a missing section is reported by section_present
    out: list[Finding] = []
    for item in p.items:
        if not re.search(item.pattern, section.text):
            out.append(
                ctx.finding(
                    Location(sheet=section.sheet),
                    f"The {p.label} does not {item.label}.",
                    discriminator=item.label,
                )
            )
    return out
