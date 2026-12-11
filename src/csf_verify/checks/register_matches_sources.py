"""Each entry of the analysis's source register names a real document of the organization."""

from __future__ import annotations

from pathlib import PurePath
from typing import Any

from csf_verify import fuzzy
from csf_verify.checks.context import CheckContext, Missing, Params
from csf_verify.models import Finding, Location, RegisterEntry


class P(Params):
    """``threshold``: minimum similarity (0-100) between a register entry's title and an
    organization source's title or file name, when the IDs differ. ``check_paths``: also
    report organization register entries whose file is not among the supplied sources."""

    threshold: int = 80
    check_paths: bool = True


def _matches(entry: RegisterEntry, org: list[RegisterEntry], threshold: int) -> bool:
    for o in org:
        if entry.id == o.id:
            return True
        names = [o.title, PurePath(o.path).stem.replace("_", " ").replace("-", " ")]
        if entry.title and any(
            n and fuzzy.token_set_ratio(entry.title.lower(), n.lower()) >= threshold for n in names
        ):
            return True
    return False


def check(ctx: CheckContext, params: dict[str, Any]) -> list[Finding]:
    p = P.model_validate(params)
    if ctx.org_register is None:
        return []
    out: list[Finding] = []
    for entry in ctx.analysis.source_register or []:
        if not _matches(entry, ctx.org_register, p.threshold):
            out.append(
                ctx.finding(
                    Location(sheet=ctx.analysis.source_register_sheet, row=entry.row, column="A"),
                    f"Source register entry {entry.id} matches no document in the "
                    "organization's source list.",
                    evidence=f"{entry.id} {entry.title}".strip(),
                    discriminator=entry.id,
                )
            )
    if p.check_paths and ctx.sources is not None:
        names = {s.path for s in ctx.sources}
        for o in ctx.org_register:
            if o.path and PurePath(o.path).name not in names:
                out.append(
                    ctx.finding(
                        Location(sheet="source register (organization)", row=o.row, column="C"),
                        f"Organization source {o.id} points to {o.path}, which is not among the "
                        "supplied sources.",
                        evidence=f"{o.id},{o.title},{o.path}",
                        discriminator=f"path:{o.id}",
                    )
                )
    return out


def needs(ctx: CheckContext, params: dict[str, Any]) -> list[Missing]:
    p = P.model_validate(params)
    if ctx.org_register is None:
        return [Missing(input="--register")]
    if p.check_paths and ctx.sources is None:
        return [Missing(input="--sources", partial=True)]
    return []
