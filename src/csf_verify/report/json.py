"""findings.json: the machine-readable report. Sorted keys, stable order, no timestamps inside
findings, so the same inputs give byte-identical output."""

from __future__ import annotations

import json

from csf_verify.models import FindingsReport


def to_json(report: FindingsReport) -> str:
    data = report.model_dump(mode="json")
    if data["run"].get("ai") is None:  # runs without --ai keep the same bytes as before v0.6
        del data["run"]["ai"]
    return json.dumps(data, sort_keys=True, indent=2, ensure_ascii=False) + "\n"


def from_json(text: str) -> FindingsReport:
    return FindingsReport.model_validate_json(text)
