"""Cells this use case leaves untouched are empty."""

from __future__ import annotations

from typing import Any

from csf_verify.checks.context import CheckContext, LevelParams
from csf_verify.models import Finding, Location


class P(LevelParams):
    """``columns``: columns that must stay empty on rows at ``level``. ``summarize_above``:
    when more than this many rows hold content in these columns, report one finding for the
    whole sheet instead of one per cell (0: always one per cell). A workbook that already
    held the other half of the template (for example a Current Profile under a Target
    Profile pass) fills these columns on most rows, and csf-verify cannot tell content that
    was already there from content the AI added."""

    columns: list[str]
    summarize_above: int = 0


def _label(ctx: CheckContext, col: str) -> str:
    name = ctx.column_name(col)
    return f"Column {col} ({name})" if name else f"Column {col}"


def check(ctx: CheckContext, params: dict[str, Any]) -> list[Finding]:
    p = P.model_validate(params)
    filled = [(row, col) for row in ctx.rows(p.level) for col in p.columns if row.cell(col).strip()]
    rows = list(dict.fromkeys(row.outcome_id for row, _ in filled))
    if p.summarize_above and len(rows) > p.summarize_above:
        span = f"{p.columns[0]} to {p.columns[-1]}" if len(p.columns) > 1 else p.columns[0]
        shown = ", ".join(rows[:10]) + (", ..." if len(rows) > 10 else "")
        return [
            ctx.finding(
                Location(sheet=filled[0][0].sheet),
                f"Columns {span} have content in {len(rows)} rows ({len(filled)} cells); this "
                "use case leaves them untouched. If the workbook already held this content "
                "before the AI pass (for example the other half of NIST's Current and Target "
                "Profile template), this is expected: compare with the input workbook. "
                "csf-verify cannot tell existing content from new content.",
                evidence=shown,
            )
        ]
    return [
        ctx.finding(
            ctx.at(row, col),
            f"{_label(ctx, col)} has content for {row.outcome_id}; this use case leaves it empty.",
            evidence=row.cell(col),
        )
        for row, col in filled
    ]
