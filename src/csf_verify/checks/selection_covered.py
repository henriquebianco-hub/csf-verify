"""Every outcome a selection file selects (such as a community profile) is in the analysis and
marked as included.

The selection file is a separate input. Where to read it (sheet, header names, the priority
values that mean "not selected") and which column and values mark an outcome as included in the
analysis come from the rule's params, so the check holds no template-specific strings.
"""

from __future__ import annotations

from typing import Any

from pydantic import Field

from csf_verify.checks.context import CheckContext, Missing, Params, split_prefix
from csf_verify.loaders.selection import Selection, SelectionLayout, read_selection
from csf_verify.models import Finding, Location, Row


class P(Params):
    """``column`` and ``values``: the analysis column, and the values one of which it must start
    with, for an outcome to count as included. ``id_headers``, ``priority_headers``,
    ``rationale_headers``, ``sheet``, ``not_selected`` and ``name_*``: where to read the selection
    file (see ``SelectionLayout``). ``label``: what messages call the selection file;
    ``target``: what they call the analysis. ``input``: the option that supplies the file, named
    when it is missing. ``max_listed``: how many unknown outcome IDs a message names.
    ``catalogs``: other catalogs (beside the CSF Core) whose outcomes the selection may hold
    and that are checked the same way, such as ``privacy-framework-1.0``."""

    column: str
    values: list[str]
    id_headers: list[str]
    priority_headers: list[str] = Field(default_factory=list)
    rationale_headers: list[str] = Field(default_factory=list)
    sheet: str = ""
    not_selected: list[str] = Field(default_factory=list)
    name_sheet: str = ""
    name_label: str = ""
    name_header: str = ""
    label: str = "the selection"
    target: str = "the analysis"
    input: str = "--community-profile"
    max_listed: int = 10
    catalogs: list[str] = Field(default_factory=list)


def _layout(p: P) -> SelectionLayout:
    return SelectionLayout(
        id_headers=tuple(p.id_headers),
        priority_headers=tuple(p.priority_headers),
        rationale_headers=tuple(p.rationale_headers),
        sheet=p.sheet,
        not_selected=tuple(p.not_selected),
        name_sheet=p.name_sheet,
        name_label=p.name_label,
        name_header=p.name_header,
    )


def _who(p: P, sel: Selection) -> str:
    return f"{p.label} '{sel.name}'" if sel.name else p.label


def check(ctx: CheckContext, params: dict[str, Any]) -> list[Finding]:
    p = P.model_validate(params)
    if ctx.community_profile is None:
        return []
    sel = read_selection(ctx.community_profile, _layout(p))
    catalogs = [ctx.core, *(ctx.catalog(name) for name in p.catalogs)]
    known = {oid for c in catalogs for oid in c.ids("all")}
    rows: dict[str, Row] = {}
    for r in ctx.analysis.rows:
        rows.setdefault(r.outcome_id, r)
    who = _who(p, sel)
    out: list[Finding] = []
    unknown: list[str] = []
    for o in sel.selected:
        if o.outcome_id not in known:
            unknown.append(o.outcome_id)
            continue
        pri = f" (priority {o.priority})" if sel.by_priority else ""
        row = rows.get(o.outcome_id)
        if row is None:
            out.append(
                ctx.finding(
                    Location(sheet=ctx.analysis.sheet, outcome_id=o.outcome_id),
                    f"{who[0].upper()}{who[1:]} selects {o.outcome_id}{pri}, but "
                    f"{p.target} has no row for it.",
                )
            )
            continue
        text = row.cell(p.column)
        prefix, _ = split_prefix(text, p.values)
        if prefix is not None:
            continue
        said = f"says '{text.strip()}'" if text.strip() else "is blank"
        out.append(
            ctx.finding(
                ctx.at(row, p.column),
                f"{who[0].upper()}{who[1:]} selects {o.outcome_id}{pri}, but "
                f"{ctx.where(p.column)} {said}, so {p.target} does not include it.",
                evidence=text,
            )
        )
    if unknown:
        listed = ", ".join(unknown[: p.max_listed])
        more = f" and {len(unknown) - p.max_listed} more" if len(unknown) > p.max_listed else ""
        out.append(
            ctx.finding(
                Location(sheet=ctx.analysis.sheet),
                f"{len(unknown)} outcome ID(s) that {who} selects are not "
                f"{' or '.join(c.name for c in catalogs)} outcomes, so their coverage was not "
                "checked: "
                f"{listed}{more}.",
                discriminator="unknown-ids",
            )
        )
    return out


def needs(ctx: CheckContext, params: dict[str, Any]) -> list[Missing]:
    if ctx.community_profile is not None:
        return []
    return [Missing(input=str(params.get("input", P.model_fields["input"].default)))]
