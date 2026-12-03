"""Cells this use case leaves untouched are empty."""

from __future__ import annotations

from typing import Any

from csf_verify.checks.context import CheckContext, LevelParams
from csf_verify.models import Finding


class P(LevelParams):
    """``columns``: columns that must stay empty on rows at ``level``."""

    columns: list[str]


def check(ctx: CheckContext, params: dict[str, Any]) -> list[Finding]:
    p = P.model_validate(params)
    out: list[Finding] = []
    for row in ctx.rows(p.level):
        for col in p.columns:
            text = row.cell(col)
            if text.strip():
                name = ctx.column_name(col)
                label = f"Column {col} ({name})" if name else f"Column {col}"
                out.append(
                    ctx.finding(
                        ctx.at(row, col),
                        f"{label} has content for {row.outcome_id}; this use case leaves it empty.",
                        evidence=text,
                    )
                )
    return out
