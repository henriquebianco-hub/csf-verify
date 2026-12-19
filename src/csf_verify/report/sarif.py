"""findings.sarif: SARIF 2.1.0 for CI tools such as GitHub code scanning.

A pure function of the findings report, like every other output: sorted keys, stable order and
no timestamps, so the same inputs give byte-identical output. Spreadsheet locations map to the
analysis file with ``region.startLine`` set to the spreadsheet row (the line, for CSV input);
the sheet, cell and CSF outcome are kept as logical locations and result properties.
"""

from __future__ import annotations

import json
from typing import Any

from csf_verify.models import Finding, FindingsReport, RuleInfo
from csf_verify.report.view import not_run_text

SARIF_SCHEMA = "https://json.schemastore.org/sarif-2.1.0.json"
SARIF_VERSION = "2.1.0"
INFORMATION_URI = "https://github.com/henriquebianco-hub/csf-verify"
RULE_DOCS = INFORMATION_URI + "/blob/main/docs/rules/{profile}.md#{anchor}"
LEVEL = {"error": "error", "warning": "warning", "info": "note"}
LAYER_LABEL = {
    "baseline": "",
    "extension": "Extension, not NIST guidance",
    "ai-advisory": "AI-assisted, advisory",
}


def _labeled(text: str, layer: str) -> str:
    label = LAYER_LABEL.get(layer, "")
    return f"[{label}] {text}" if label else text


def _rule(rule_id: str, info: RuleInfo) -> dict[str, Any]:
    src = info.source
    source_line = f"Source: {src.document}" + (f", {src.locator}" if src.locator else "") + "."
    help_lines = [info.title + ".", source_line]
    if src.quote:
        help_lines.append(f'Quote: "{src.quote}"')
    if info.notes:
        help_lines.append("How it is applied: " + " ".join(info.notes.split()))
    rule: dict[str, Any] = {
        "id": rule_id,
        "name": rule_id,
        "shortDescription": {"text": _labeled(info.title, info.layer)},
        "fullDescription": {"text": _labeled(info.title + ". " + source_line, info.layer)},
        "help": {"text": "\n".join(help_lines)},
        "helpUri": RULE_DOCS.format(profile=info.profile, anchor=rule_id.replace(".", "")),
        "defaultConfiguration": {"level": LEVEL[info.severity]},
        "properties": {
            "check": info.check,
            "layer": info.layer,
            "profile": info.profile,
            "source": src.model_dump(mode="json"),
            "tags": sorted({info.layer, info.profile, "csf-2.0"}),
        },
    }
    return rule


def _result(
    f: Finding, rule_index: int | None, artifact: str, fmt: str = "workbook"
) -> dict[str, Any]:
    loc = f.location
    physical: dict[str, Any] = {"artifactLocation": {"uri": artifact, "index": 0}}
    if loc.row and fmt != "docx":  # a .docx paragraph number is not a line
        physical["region"] = {"startLine": loc.row}
    logical = []
    if loc.outcome_id:
        logical.append({"name": loc.outcome_id, "kind": "csfOutcome"})
    if loc.sheet:
        cell = f"{loc.sheet}!{loc.cell}" if loc.cell else loc.sheet
        if fmt != "workbook":
            logical.append({"name": loc.sheet, "kind": "section"})
        else:
            logical.append({"name": cell, "kind": "sheet" if not loc.cell else "cell"})
    location: dict[str, Any] = {"physicalLocation": physical}
    if logical:
        location["logicalLocations"] = logical
    result: dict[str, Any] = {
        "ruleId": f.rule_id,
        "level": LEVEL[f.severity],
        "message": {"text": _labeled(f.message, f.layer)},
        "locations": [location],
        "partialFingerprints": {"csfVerifyFindingId/v1": f.id},
        "properties": {
            "findingId": f.id,
            "layer": f.layer,
            "sheet": loc.sheet,
            "cell": loc.cell,
            "outcomeId": loc.outcome_id,
            "evidence": f.evidence,
        },
    }
    if rule_index is not None:
        result["ruleIndex"] = rule_index
    return result


def to_sarif(report: FindingsReport) -> str:
    run_info = report.run
    rule_ids = sorted(report.rules)
    index = {rid: i for i, rid in enumerate(rule_ids)}
    analysis = next((i for i in run_info.inputs if i.role == "analysis"), None)
    artifact = analysis.name if analysis else "analysis"
    artifacts = [
        {
            "location": {"uri": i.name},
            "roles": ["analysisTarget"] if i.role == "analysis" else ["referencedOnCommandLine"],
            "hashes": {"sha-256": i.sha256},
            "properties": {"role": i.role},
        }
        for i in run_info.inputs
    ]
    doc = {
        "$schema": SARIF_SCHEMA,
        "version": SARIF_VERSION,
        "runs": [
            {
                "tool": {
                    "driver": {
                        "name": run_info.tool,
                        "version": run_info.tool_version,
                        "semanticVersion": run_info.tool_version,
                        "informationUri": INFORMATION_URI,
                        "rules": [_rule(rid, report.rules[rid]) for rid in rule_ids],
                    }
                },
                "artifacts": artifacts,
                "invocations": [
                    {
                        "executionSuccessful": True,
                        "toolConfigurationNotifications": [
                            {
                                "level": "warning",
                                "message": {"text": not_run_text(item)},
                                "associatedRule": {
                                    "id": item.rule_id,
                                    "index": index[item.rule_id],
                                },
                            }
                            for item in run_info.not_run
                            if item.rule_id in index
                        ],
                    }
                ],
                "results": [
                    _result(f, index.get(f.rule_id), artifact, report.run.analysis.format)
                    for f in report.findings
                ],
                "columnKind": "unicodeCodePoints",
                "properties": {
                    "useCase": run_info.use_case,
                    "promptVariant": run_info.prompt_variant,
                    "profiles": [p.model_dump(mode="json") for p in run_info.profiles],
                    "core": run_info.core.model_dump(mode="json"),
                    "catalogs": [c.model_dump(mode="json") for c in run_info.catalogs],
                    "notices": run_info.notices,
                    **(
                        {"analysisVariant": run_info.analysis_variant}
                        if run_info.analysis_variant
                        else {}
                    ),
                },
            }
        ],
    }
    return json.dumps(doc, sort_keys=True, indent=2, ensure_ascii=False) + "\n"
