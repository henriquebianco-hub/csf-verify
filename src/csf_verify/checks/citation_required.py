"""Every claim carries a citation ID."""

from __future__ import annotations

import re
from typing import Any

from pydantic import Field

from csf_verify.checks.context import (
    CheckContext,
    LevelParams,
    Missing,
    citation_keys_missing,
    split_prefix,
)
from csf_verify.models import Finding


class P(LevelParams):
    """``columns``: cells that must cite. ``exempt_prefixes``: cells starting with these make
    no claim to cite (for example a rating meaning "sources silent"). ``exempt_patterns``:
    regular expressions marking a cell that states an absence rather than a claim.
    ``exempt_column`` with ``exempt_column_prefixes``: rows whose other column starts with one of
    these (for example a status meaning "absent from the artifacts") need no citation.
    ``only_patterns``: when set, only cells matching one of these regular expressions are
    checked (for example cells that start with an absence statement and go on). ``message``:
    the finding's text, with ``{where}`` (the column) and ``{outcome}`` filled in."""

    columns: list[str]
    exempt_prefixes: list[str] = Field(default_factory=list)
    exempt_patterns: list[str] = Field(default_factory=list)
    exempt_column: str = ""
    exempt_column_prefixes: list[str] = Field(default_factory=list)
    only_patterns: list[str] = Field(default_factory=list)
    message: str = "{where} for {outcome} makes a claim with no citation ID."


def needs(ctx: CheckContext, params: dict[str, Any]) -> list[Missing]:
    return citation_keys_missing(ctx)


def check(ctx: CheckContext, params: dict[str, Any]) -> list[Finding]:
    p = P.model_validate(params)
    if not ctx.citations.patterns:
        return []  # no citation keys: listed under Checks not run (see needs)
    exempt = [re.compile(x) for x in p.exempt_patterns]
    only = [re.compile(x) for x in p.only_patterns]
    out: list[Finding] = []
    for row in ctx.rows(p.level):
        if p.exempt_column and split_prefix(row.cell(p.exempt_column), p.exempt_column_prefixes)[0]:
            continue
        for col in p.columns:
            text = row.cell(col)
            if not text.strip():
                continue
            if p.exempt_prefixes and split_prefix(text, p.exempt_prefixes)[0] is not None:
                continue
            if only and not any(rx.search(text) for rx in only):
                continue
            if any(rx.search(text) for rx in exempt):
                continue
            if not ctx.citations_in(text, col, row.row):
                out.append(
                    ctx.finding(
                        ctx.at(row, col),
                        p.message.format(where=ctx.where(col), outcome=row.outcome_id),
                        evidence=text,
                    )
                )
    return out
