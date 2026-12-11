"""Claims agree with the system of record.

The comparisons come from the organization's config (``record_checks`` in
csf-verify.org.yaml), because which claim maps to which inventory field is specific to each
organization. This check type runs them.
"""

from __future__ import annotations

import re
from datetime import date
from typing import Any

from csf_verify.checks.context import CheckContext, Missing, Params
from csf_verify.config import RecordCheck
from csf_verify.loaders.records import field
from csf_verify.models import Finding, Record


class P(Params):
    """``max_listed``: how many conflicting record IDs a message names."""

    max_listed: int = 5


def _value(rc: RecordCheck, assessment: date | None) -> str | list[str] | None:
    if rc.value == "{assessment_date}":
        return assessment.isoformat() if assessment else None
    return rc.value


def _violates(record: Record, rc: RecordCheck, value: str | list[str]) -> bool:
    actual = field(record, [rc.field]).strip()
    if rc.op in ("date_on_or_after", "date_after"):
        try:
            got, want = date.fromisoformat(actual[:10]), date.fromisoformat(str(value)[:10])
        except ValueError:
            return True  # an unreadable date cannot support the claim
        return got < want if rc.op == "date_on_or_after" else got <= want
    values = [value] if isinstance(value, str) else value
    if rc.op in ("equals", "in"):
        return actual not in values
    return actual in values  # not_equals, not_in


def check(ctx: CheckContext, params: dict[str, Any]) -> list[Finding]:
    p = P.model_validate(params)
    out: list[Finding] = []
    for rc in ctx.org.record_checks:
        records = ctx.records.get(rc.record_set)
        if records is None:
            continue
        value = _value(rc, ctx.org.assessment_date)
        claim = re.compile(rc.claim_pattern, re.IGNORECASE)
        for row in ctx.analysis.rows:
            if rc.outcome_ids and row.outcome_id not in rc.outcome_ids:
                continue
            for col in rc.columns:
                text = row.cell(col)
                if not claim.search(text):
                    continue
                if value is None:
                    out.append(
                        ctx.finding(
                            ctx.at(row, col),
                            f"Cannot test '{rc.description}': no assessment_date in the "
                            "organization config.",
                            evidence=text,
                            discriminator=rc.id,
                        )
                    )
                    continue
                pool = [
                    r
                    for r in records
                    if all(field(r, [k]).strip() == v for k, v in rc.where.items())
                ]
                bad = [r for r in pool if _violates(r, rc, value)]
                if bad:
                    ids = [field(r, [rc.record_id_field]) or f"row {r.row}" for r in bad]
                    listed = ", ".join(ids[: p.max_listed])
                    more = f" and {len(ids) - p.max_listed} more" if len(ids) > p.max_listed else ""
                    out.append(
                        ctx.finding(
                            ctx.at(row, col),
                            f"{row.outcome_id} claims {rc.description}, but {len(bad)} of "
                            f"{len(pool)} {rc.record_set} records disagree ({listed}{more}).",
                            evidence=text,
                            discriminator=rc.id,
                        )
                    )
    return out


def needs(ctx: CheckContext, params: dict[str, Any]) -> list[Missing]:
    checks = ctx.org.record_checks
    if not checks:
        return [Missing(input="record_checks in --org-config")]
    # A missing assessment_date is reported as a finding where the claim appears.
    blocked = [rc for rc in checks if rc.record_set not in ctx.records]
    partial = len(blocked) < len(checks)
    sets = sorted({rc.record_set for rc in blocked})
    return [Missing(input=f"--records {name}.csv", partial=partial) for name in sets]
