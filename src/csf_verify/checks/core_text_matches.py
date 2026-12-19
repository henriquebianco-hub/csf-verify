"""The outcome text in the table matches the official CSF Core text (or, with ``catalog``, the
text of another catalog's outcomes, such as the Privacy Framework 1.0 Core)."""

from __future__ import annotations

import difflib
import re
from typing import Any

from pydantic import Field

from csf_verify import fuzzy
from csf_verify.checks.context import CheckContext, Params
from csf_verify.core import CSF
from csf_verify.models import Finding


class P(Params):
    """``column``: the column holding outcome text. A row is reported when the similarity
    (0-100) between the normalized texts is under ``threshold`` and at least ``floor``, so one
    rule can screen for large differences and another for any word changed. ``accepted``: other
    wordings of an outcome that count as a match (for example a NIST template's own wording),
    keyed by outcome ID. ``catalog``: the catalog whose outcomes are compared (``csf-2.0`` by
    default); rows whose ID is not in it are left alone."""

    catalog: str = CSF
    column: str = "B"
    threshold: int = 90
    floor: int = 0
    accepted: dict[str, list[str]] = Field(default_factory=dict)


def normalize(text: str) -> str:
    text = text.lower().replace("’", "'").replace("‘", "'")
    text = re.sub(r"[—–-]", "-", text)
    return " ".join(text.split()).rstrip(".")


def _words(text: str) -> list[str]:
    return re.findall(r"[\w'-]+", normalize(text))


def word_changes(given: str, official: str, limit: int = 3) -> str:
    """The words that differ, as "'identified' for 'understood'", "'external' missing" or
    "'x' added"; at most ``limit`` changes, then "and N more"."""
    a, b = _words(official), _words(given)
    parts: list[str] = []
    for op, i1, i2, j1, j2 in difflib.SequenceMatcher(a=a, b=b, autojunk=False).get_opcodes():
        old, new = " ".join(a[i1:i2]), " ".join(b[j1:j2])
        if op == "replace":
            parts.append(f"'{new}' for '{old}'")
        elif op == "delete":
            parts.append(f"'{old}' missing")
        elif op == "insert":
            parts.append(f"'{new}' added")
    if len(parts) > limit:
        return "; ".join(parts[:limit]) + f"; and {len(parts) - limit} more"
    return "; ".join(parts)


def check(ctx: CheckContext, params: dict[str, Any]) -> list[Finding]:
    p = P.model_validate(params)
    catalog = ctx.catalog(p.catalog)
    out: list[Finding] = []
    for row in ctx.analysis.rows:
        element = catalog.get(row.outcome_id)
        text = row.cell(p.column)
        if element is None or not text:
            continue
        given = normalize(text)
        if any(given == normalize(v) for v in p.accepted.get(row.outcome_id, [])):
            continue
        score = fuzzy.ratio(given, normalize(element.text))
        if p.floor <= score < p.threshold:
            changes = word_changes(text, element.text)
            out.append(
                ctx.finding(
                    ctx.at(row, p.column),
                    f"Outcome text for {row.outcome_id} differs from the {catalog.name} Core "
                    f"text (similarity {round(score)}%" + (f": {changes})." if changes else ")."),
                    evidence=text,
                )
            )
    return out
