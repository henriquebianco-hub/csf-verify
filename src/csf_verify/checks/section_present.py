"""A required part of the analysis outside the main table exists and is not empty."""

from __future__ import annotations

from typing import Any

from csf_verify.checks.context import CheckContext, Params
from csf_verify.models import Finding, Location


class P(Params):
    """``section``: one of the sections the profile layout declares (register, assumptions,
    verification). ``label``: how the message names it. ``min_entries``: entries the section
    must hold, for sections that are parsed into entries."""

    section: str
    label: str
    min_entries: int = 0


def check(ctx: CheckContext, params: dict[str, Any]) -> list[Finding]:
    p = P.model_validate(params)
    section = ctx.analysis.sections.get(p.section)
    if section is None:
        return []
    if not section.present:
        kind = "sheet" if ctx.analysis.format == "workbook" else "heading"
        return [
            ctx.finding(
                Location(sheet=section.sheet),
                f"The analysis has no {p.label} (looked for a {kind} named '{section.sheet}').",
            )
        ]
    if not section.text.strip():
        # An empty sheet used to count as present, so a run that never wrote part 4 but still
        # had a "Verification" sheet passed (seen in a split-by-Function run, Dec 18).
        what = (
            "sheet is empty" if ctx.analysis.format == "workbook" else "has a heading but no text"
        )
        return [
            ctx.finding(Location(sheet=section.sheet), f"The {p.label} ('{section.sheet}') {what}.")
        ]
    entries: list[object] | None = {
        "register": ctx.analysis.source_register,
        "assumptions": ctx.analysis.assumptions,
    }.get(p.section)  # type: ignore[assignment]
    if p.min_entries and entries is not None and len(entries) < p.min_entries:
        return [
            ctx.finding(
                Location(sheet=section.sheet),
                f"The {p.label} has {len(entries)} recognizable entries; at least "
                f"{p.min_entries} expected.",
            )
        ]
    return []
