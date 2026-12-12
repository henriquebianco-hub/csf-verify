"""When a cell cites a record with a given field value, another cell must hold one of a set of
values (for example: a row citing a top-priority requirement is targeted at that priority).

The records come from the system of record (``--records``); nothing runs without them.
"""

from __future__ import annotations

from typing import Any

from csf_verify.checks.context import CheckContext, LevelParams, Missing, citation_keys_missing
from csf_verify.loaders.records import field
from csf_verify.models import Finding


class P(LevelParams):
    """``column``: the cell whose citations are read. ``citation_kind``: which citations.
    ``record_set``: the records file, by name without extension. ``id_field``: the record field
    a citation ID must equal. ``field`` and ``values``: records whose field holds one of these
    values trigger the rule. ``target_column`` and ``target_values``: the cell that must then
    hold one of these values (ignoring case). ``reason``: appended to the message."""

    column: str
    citation_kind: str
    record_set: str
    id_field: str = "id"
    field: str
    values: list[str]
    target_column: str
    target_values: list[str]
    reason: str = ""


def check(ctx: CheckContext, params: dict[str, Any]) -> list[Finding]:
    p = P.model_validate(params)
    records = ctx.records.get(p.record_set)
    if records is None:
        return []
    by_id = {field(r, [p.id_field]).strip(): r for r in records}
    wanted = {v.lower() for v in p.values}
    allowed = {v.lower() for v in p.target_values}
    tail = f" {p.reason}" if p.reason else ""
    out: list[Finding] = []
    for row in ctx.rows(p.level):
        text = row.cell(p.column)
        hits: list[tuple[str, str]] = []
        for c in ctx.citations_in(text, p.column, row.row):
            if c.kind != p.citation_kind or c.target_id not in by_id:
                continue
            value = field(by_id[c.target_id], [p.field]).strip()
            if value.lower() in wanted and (c.target_id, value) not in hits:
                hits.append((c.target_id, value))
        target = row.cell(p.target_column).strip()
        if hits and target.lower() not in allowed:
            cited = ", ".join(f"{i} ({p.field} {v})" for i, v in hits)
            out.append(
                ctx.finding(
                    ctx.at(row, p.target_column),
                    f"{row.outcome_id} cites {cited}, but column {p.target_column} is "
                    f"'{target or 'blank'}'.{tail}",
                    evidence=text,
                )
            )
    return out


def needs(ctx: CheckContext, params: dict[str, Any]) -> list[Missing]:
    p = P.model_validate(params)
    missing = (
        [] if p.record_set in ctx.records else [Missing(input=f"--records {p.record_set}.csv")]
    )
    return missing + citation_keys_missing(ctx, [p.citation_kind])
