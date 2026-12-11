"""A cell must, or must not, match regular expressions, optionally only on rows where a cell
matches a condition.

Use it for wording rules: a required label or phrase, a required marker once a condition holds
(for example a reason in one column when another column says the row is excluded), or wording
a use case rules out. Every pattern carries a label that completes the finding's message.
"""

from __future__ import annotations

import re
from typing import Any

from pydantic import Field

from csf_verify.checks.context import CheckContext, LevelParams, Params
from csf_verify.models import Finding


class Pattern(Params):
    """``pattern``: a regular expression (use ``(?i)`` to ignore case). A named group ``show``,
    if present, is the part a forbidden match quotes. ``label``: completes the message, as in
    "Column N for ID.AM-01 does not <label>" (required) or "Column N for ID.AM-01 <label>"
    (forbidden)."""

    pattern: str
    label: str


class P(LevelParams):
    """``column``: the cell to test. ``when_column`` (default ``column``) and ``when_pattern``:
    test only rows where that cell matches. ``require``: patterns the cell must match.
    ``forbid``: patterns it must not match. ``skip_blank``: leave blank cells to another rule
    (default true). ``reason``: a short clause appended to every message."""

    column: str
    when_column: str | None = None
    when_pattern: str | None = None
    require: list[Pattern] = Field(default_factory=list)
    forbid: list[Pattern] = Field(default_factory=list)
    skip_blank: bool = True
    reason: str = ""


def _quote(m: re.Match[str]) -> str:
    shown = m.group("show") if "show" in m.re.groupindex else m.group(0)
    return " ".join((shown or m.group(0)).split())[:60]


def check(ctx: CheckContext, params: dict[str, Any]) -> list[Finding]:
    p = P.model_validate(params)
    when = re.compile(p.when_pattern) if p.when_pattern else None
    required = [(re.compile(x.pattern), x.label) for x in p.require]
    forbidden = [(re.compile(x.pattern), x.label) for x in p.forbid]
    tail = f" {p.reason}" if p.reason else ""
    out: list[Finding] = []
    for row in ctx.rows(p.level):
        text = row.cell(p.column)
        if p.skip_blank and not text.strip():
            continue
        if when is not None and not when.search(row.cell(p.when_column or p.column)):
            continue
        loc = ctx.at(row, p.column)
        for rx, label in required:
            if not rx.search(text):
                out.append(
                    ctx.finding(
                        loc,
                        f"Column {p.column} for {row.outcome_id} does not {label}.{tail}",
                        evidence=text,
                        discriminator=f"require:{label}",
                    )
                )
        for rx, label in forbidden:
            m = rx.search(text)
            if m:
                out.append(
                    ctx.finding(
                        loc,
                        f"Column {p.column} for {row.outcome_id} {label} ('{_quote(m)}').{tail}",
                        evidence=text,
                        discriminator=f"forbid:{label}",
                    )
                )
    return out
