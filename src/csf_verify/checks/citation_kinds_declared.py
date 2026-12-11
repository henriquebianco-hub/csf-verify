"""The run knows how to recognize each kind of citation the use case relies on.

Some use cases cite the organization's own document keys, which only the organization can
declare (``citations`` in csf-verify.org.yaml). Without them, citation rules cannot run.
"""

from __future__ import annotations

from typing import Any

from csf_verify.checks.context import CheckContext, Params
from csf_verify.models import Finding, Location


class P(Params):
    """``kinds``: citation kinds that must have a pattern. ``any``: one of them is enough."""

    kinds: list[str]
    any: bool = False


def check(ctx: CheckContext, params: dict[str, Any]) -> list[Finding]:
    p = P.model_validate(params)
    missing = [k for k in p.kinds if k not in ctx.citations.patterns]
    if not missing or (p.any and len(missing) < len(p.kinds)):
        return []
    if p.any:
        return [
            ctx.finding(
                Location(sheet=ctx.analysis.sheet),
                f"No citation pattern is declared for any of: {', '.join(p.kinds)}. Citation "
                "rules did not run; declare the organization's citation keys under "
                "'citations' in csf-verify.org.yaml.",
            )
        ]
    return [
        ctx.finding(
            Location(sheet=ctx.analysis.sheet),
            f"No citation pattern is declared for: {', '.join(missing)}. Citation rules for "
            "these kinds did not run; declare the organization's citation keys under "
            "'citations' in csf-verify.org.yaml.",
        )
    ]
