"""Every outcome ID in the table exists in the CSF 2.0 Core."""

from __future__ import annotations

from typing import Any

from csf_verify.checks.context import CheckContext, Params
from csf_verify.core import level_of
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
        if level_of(oid) is None:
            msg = f"'{oid}' is not a CSF outcome identifier."
        else:
            version = ctx.core.version
            msg = f"{oid} is not in the CSF {version} Core (outdated, withdrawn or mistyped)."
        out.append(ctx.finding(ctx.at(row, col), msg, evidence=row.cell(col)))
    return out
