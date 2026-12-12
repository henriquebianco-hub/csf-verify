"""findings.sarif: SARIF 2.1.0 with the properties GitHub code scanning requires, built from the
same findings as findings.json, deterministic, and labeled by layer."""

from __future__ import annotations

import json

import pytest

from csf_verify.report.json import from_json
from csf_verify.report.sarif import to_sarif
from tests.conftest import EXAMPLE

FOLDERS = [EXAMPLE / "expected", EXAMPLE / "uc3" / "expected", EXAMPLE / "uc1" / "expected"]


@pytest.mark.parametrize("folder", FOLDERS, ids=["uc2", "uc3", "uc1"])
def test_sarif_matches_findings_json(folder) -> None:  # type: ignore[no-untyped-def]
    report = from_json((folder / "findings.json").read_text(encoding="utf-8"))
    sarif = json.loads((folder / "findings.sarif").read_text(encoding="utf-8"))
    assert sarif["version"] == "2.1.0" and sarif["$schema"].endswith("sarif-2.1.0.json")
    (run,) = sarif["runs"]
    driver = run["tool"]["driver"]
    assert driver["name"] == "csf-verify" and driver["version"] == report.run.tool_version
    rules = driver["rules"]
    for rule in rules:  # GitHub code scanning: these need explicit, non-empty values
        for key in ("shortDescription", "fullDescription", "help"):
            assert rule[key]["text"].strip(), (rule["id"], key)
        assert rule["defaultConfiguration"]["level"] in ("error", "warning", "note")
    results = run["results"]
    assert [r["partialFingerprints"]["csfVerifyFindingId/v1"] for r in results] == [
        f.id for f in report.findings
    ]
    level = {"error": "error", "warning": "warning", "info": "note"}
    for r, f in zip(results, report.findings, strict=True):
        assert r["ruleId"] == f.rule_id and rules[r["ruleIndex"]]["id"] == f.rule_id
        assert r["level"] == level[f.severity]
        label = "[Extension, not NIST guidance] " if f.layer == "extension" else ""
        assert r["message"]["text"] == label + f.message
        phys = r["locations"][0]["physicalLocation"]
        assert phys["artifactLocation"]["uri"] == run["artifacts"][0]["location"]["uri"]
        if f.location.row and report.run.analysis.format != "docx":
            assert phys["region"]["startLine"] == f.location.row
        elif report.run.analysis.format == "docx":  # paragraph numbers are not lines
            assert "region" not in phys
    assert run["artifacts"][0]["roles"] == ["analysisTarget"]
    assert {a["hashes"]["sha-256"] for a in run["artifacts"]} == {
        i.sha256 for i in report.run.inputs
    }


def test_sarif_is_deterministic_and_labels_layers() -> None:
    report = from_json((EXAMPLE / "expected" / "findings.json").read_text(encoding="utf-8"))
    assert to_sarif(report) == to_sarif(report)
    ext = report.findings[0].model_copy(update={"layer": "extension"})
    report = report.model_copy(update={"findings": [ext, *report.findings[1:]]})
    first = json.loads(to_sarif(report))["runs"][0]["results"][0]
    assert first["message"]["text"].startswith("[Extension, not NIST guidance] ")
    assert first["properties"]["layer"] == "extension"


def test_findings_without_a_row_have_no_region() -> None:
    report = from_json((EXAMPLE / "expected" / "findings.json").read_text(encoding="utf-8"))
    sarif = json.loads(to_sarif(report))
    rowless = [
        r
        for r, f in zip(sarif["runs"][0]["results"], report.findings, strict=True)
        if not f.location.row
    ]
    assert rowless and all("region" not in r["locations"][0]["physicalLocation"] for r in rowless)
