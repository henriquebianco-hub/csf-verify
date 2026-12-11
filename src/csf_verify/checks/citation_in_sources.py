"""Every cited locator exists in the source documents: a cited risk or control ID appears in
some source, and a cited section exists in the document it names.

This catches citations an AI made up. It needs the source documents (``--sources``).
"""

from __future__ import annotations

import re
from typing import Any

from csf_verify.checks.context import CheckContext, LevelParams, Missing
from csf_verify.models import Citation, Finding, Source


class P(LevelParams):
    """``columns``: cells whose citations are checked. ``section_kinds``: citation kinds whose
    ID names a document and whose locator names a section in it (for example "Policy §3.2").
    Every other kind's ID must appear word for word in at least one source."""

    columns: list[str]
    section_kinds: list[str]


def needs(ctx: CheckContext, params: dict[str, Any]) -> list[Missing]:
    return [] if ctx.sources is not None else [Missing(input="--sources")]


def _words(text: str) -> set[str]:
    return set(re.findall(r"[a-z0-9]+", text.lower()))


def _documents(name: str, sources: list[Source]) -> list[Source]:
    """Sources whose file name or first line contains every word of ``name``."""
    wanted = _words(name)
    found = []
    for s in sources:
        first = s.text.strip().splitlines()[0] if s.text.strip() else ""
        if wanted and (wanted <= _words(s.path) | _words(s.title) or wanted <= _words(first)):
            found.append(s)
    return found


def _has_section(text: str, locator: str) -> bool:
    loc = locator.strip().lstrip("§").strip().rstrip(".")
    if re.fullmatch(r"[0-9]+(?:\.[0-9]+)*[a-z]?", loc):
        return re.search(rf"(?m)^\W*(?:section\s+)?{re.escape(loc)}(?:[.)\s]|$)", text) is not None
    return re.search(re.escape(loc), text, re.IGNORECASE) is not None


def _problem(c: Citation, sources: list[Source], section_kinds: list[str]) -> str | None:
    if c.kind in section_kinds:
        docs = _documents(c.target_id, sources)
        if not docs:
            return f"'{c.raw}' names a document that is not among the source files."
        if c.locator and not any(_has_section(d.text, c.locator) for d in docs):
            names = ", ".join(d.path for d in docs)
            return f"'{c.raw}' cites section {c.locator}, which {names} does not have."
        return None
    rx = re.compile(rf"(?<![\w-]){re.escape(c.target_id)}(?![\w-])")
    if not any(rx.search(s.text) for s in sources):
        return f"'{c.raw}' does not appear in any source file."
    return None


def check(ctx: CheckContext, params: dict[str, Any]) -> list[Finding]:
    p = P.model_validate(params)
    if ctx.sources is None:
        return []
    out: list[Finding] = []
    for row in ctx.rows(p.level):
        for col in p.columns:
            text = row.cell(col)
            for c in ctx.citations_in(text, col, row.row):
                problem = _problem(c, ctx.sources, p.section_kinds)
                if problem:
                    out.append(
                        ctx.finding(
                            ctx.at(row, col),
                            f"{ctx.where(col)} for {row.outcome_id}: {problem}",
                            evidence=text,
                            discriminator=c.raw,
                        )
                    )
    return out
