"""Every outcome ID in the table exists in the CSF 2.0 Core, or in another catalog the profile
names (the Privacy Framework 1.0 Core)."""

from __future__ import annotations

from typing import Any

from pydantic import Field

from csf_verify.checks.context import CheckContext, Params
from csf_verify.core import CSF, Outdated, level_of
from csf_verify.models import Finding


class P(Params):
    """``catalog``: the catalog the IDs are checked against (``csf-2.0`` by default). For any
    other catalog, only IDs with that catalog's identifier shape are checked, so a CSF ID is
    never reported against it. ``leave_to``: other catalogs whose IDs (by their identifier
    shape) this rule leaves to their own rule."""

    catalog: str = CSF
    leave_to: list[str] = Field(default_factory=list)


def check(ctx: CheckContext, params: dict[str, Any]) -> list[Finding]:
    p = P.model_validate(params)
    catalog = ctx.catalog(p.catalog)
    others = [ctx.catalog(name) for name in p.leave_to]
    scan = ctx.layout.format == "scan"
    out: list[Finding] = []
    for row in ctx.analysis.rows:
        oid = row.outcome_id
        # A scanned file ("CSF identifiers only") has one cell per row: where the ID was found.
        col = next(iter(row.cells), "") if scan else ctx.layout.outcome_id_column
        if catalog.get(oid) is not None or any(o.claims(oid) for o in others):
            continue
        if p.catalog != CSF:
            if catalog.claims(oid):
                msg = (
                    f"{oid} looks like a {catalog.name} identifier but is not in the "
                    f"{catalog.name} Core (mistyped, or from another version)."
                )
                out.append(ctx.finding(ctx.at(row, col), msg, evidence=row.cell(col)))
            continue
        version = catalog.version
        outdated = catalog.outdated(oid)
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
