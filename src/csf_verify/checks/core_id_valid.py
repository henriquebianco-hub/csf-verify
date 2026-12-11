"""Every outcome ID in the table exists in the CSF 2.0 Core."""

from __future__ import annotations

from typing import Any

from csf_verify.checks.context import CheckContext, Params
from csf_verify.core import Outdated, level_of
from csf_verify.models import Finding


class P(Params):
    """No parameters."""


def check(ctx: CheckContext, params: dict[str, Any]) -> list[Finding]:
    P.model_validate(params)
    col = ctx.layout.outcome_id_column
    out: list[Finding] = []
    for row in ctx.analysis.rows:
        oid = row.outcome_id
        if ctx.core.get(oid) is not None:
            continue
        version = ctx.core.version
        outdated = ctx.core.outdated(oid)
        if outdated is not None:
            msg = _outdated_message(outdated, version)
        elif level_of(oid) is None:
            msg = f"'{oid}' is not a CSF outcome identifier."
        else:
            msg = f"{oid} is not in the CSF {version} Core (outdated, withdrawn or mistyped)."
        out.append(ctx.finding(ctx.at(row, col), msg, evidence=row.cell(col)))
    return out


def _outdated_message(o: Outdated, version: str) -> str:
    """Where an outdated identifier went, in NIST's words."""
    if o.withdrawn is not None:
        reason = o.withdrawn.reason[0].lower() + o.withdrawn.reason[1:]
        return (
            f"{o.given} is a CSF 1.1 identifier that CSF {version} withdrew: {reason} "
            "(NIST CSF 2.0 Reference Tool)."
        )
    assert o.current is not None
    return (
        f"{o.given} is CSF 1.1 numbering; in CSF {version} this outcome is {o.csf20_id}. "
        f"Check that the row's text is the CSF {version} wording."
    )
