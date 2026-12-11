"""Required cells are filled."""

from __future__ import annotations

from typing import Any

from csf_verify.checks.context import CheckContext, LevelParams
from csf_verify.models import Finding


class P(LevelParams):
    """``columns``: columns that must not be blank on rows at ``level``."""

    columns: list[str]


def check(ctx: CheckContext, params: dict[str, Any]) -> list[Finding]:
    p = P.model_validate(params)
    out: list[Finding] = []
    for row in ctx.rows(p.level):
        for col in p.columns:
            if not row.cell(col).strip():
                name = ctx.column_name(col)
                label = f"Column {col} ({name})" if name else f"Column {col}"
                if ctx.analysis.format != "workbook":
                    label = ctx.where(col)
                out.append(ctx.finding(ctx.at(row, col), f"{label} is blank for {row.outcome_id}."))
    return out
