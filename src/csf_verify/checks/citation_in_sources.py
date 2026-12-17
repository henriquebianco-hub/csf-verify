"""Every cited locator exists in the source documents: a cited risk or control ID appears in
some source, and a cited section exists in the document it names.

This catches citations an AI made up. It needs the source documents (``--sources``).
"""

from __future__ import annotations

import re
from typing import Any

from pydantic import Field

from csf_verify.checks.context import CheckContext, LevelParams, Missing
from csf_verify.models import Citation, Finding, RegisterEntry, Source
from csf_verify.passages import documents_named, entry_documents, has_section


class P(LevelParams):
    """``columns``: cells whose citations are checked. ``section_kinds``: citation kinds whose
    ID names a document and whose locator names a section in it (for example "Policy §3.2").
    ``register_kinds``: citation kinds whose ID is a key in the analysis's own source register
    (for example "DOC-1 §7"); the register entry names the document, and a locator must be a
    section of it. A key whose document cannot be told from the register is not checked.
    ``ids_in_sources``: every other kind's ID must appear word for word in at least one source
    (off where the analysis makes up its own keys)."""

    columns: list[str]
    section_kinds: list[str] = Field(default_factory=list)
    register_kinds: list[str] = Field(default_factory=list)
    ids_in_sources: bool = True


def needs(ctx: CheckContext, params: dict[str, Any]) -> list[Missing]:
    return [] if ctx.sources is not None else [Missing(input="--sources")]


def _problem(c: Citation, sources: list[Source], p: P, register: list[RegisterEntry]) -> str | None:
    if c.kind in p.register_kinds:
        if not c.locator:
            return None
        entries = [e for e in register if e.id == c.target_id]
        docs = entry_documents(entries[0], sources) if entries else []
        if not docs:  # unregistered keys are citation-resolves' to report
            return None
        if not any(has_section(d.text, c.locator) for d in docs):
            names = ", ".join(d.path for d in docs)
            return f"'{c.raw}' cites section {c.locator}, which {names} does not have."
        return None
    if c.kind in p.section_kinds:
        docs = documents_named(c.target_id, sources)
        if not docs:
            return f"'{c.raw}' names a document that is not among the source files."
        if c.locator and not any(has_section(d.text, c.locator) for d in docs):
            names = ", ".join(d.path for d in docs)
            return f"'{c.raw}' cites section {c.locator}, which {names} does not have."
        return None
    if not p.ids_in_sources:
        return None
    rx = re.compile(rf"(?<![\w-]){re.escape(c.target_id)}(?![\w-])")
    if not any(rx.search(s.text) for s in sources):
        return f"'{c.raw}' does not appear in any source file."
    return None


def check(ctx: CheckContext, params: dict[str, Any]) -> list[Finding]:
    p = P.model_validate(params)
    if ctx.sources is None:
        return []
    register = ctx.analysis.source_register or []
    out: list[Finding] = []
    for row in ctx.rows(p.level):
        for col in p.columns:
            text = row.cell(col)
            for c in ctx.citations_in(text, col, row.row):
                problem = _problem(c, ctx.sources, p, register)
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
