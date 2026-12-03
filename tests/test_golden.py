"""Golden tests on the example pack (R1, R7, R8, R9, R13 and rule coverage)."""

from __future__ import annotations

import json
import re
from pathlib import Path

import pytest
from typer.testing import CliRunner

from csf_verify.cli import FORMATS, app, demo_inputs, write_reports
from csf_verify.engine import RunInputs, run
from csf_verify.loaders import InputFile
from csf_verify.profiles import resolve
from tests.conftest import EXAMPLE, HALVERSTON, NIST_TEMPLATE

EXPECTED = EXAMPLE / "expected"


def _demo(tmp_path: Path) -> Path:
    result = CliRunner().invoke(app, ["demo", "--out", str(tmp_path)])
    assert result.exit_code == 0, result.output
    return tmp_path


def test_demo_reproduces_expected_reports(tmp_path: Path) -> None:
    out = _demo(tmp_path)
    for name in ("findings.json", "report.md", "report.html"):
        assert (out / name).read_bytes() == (EXPECTED / name).read_bytes(), (
            f"{name} differs from examples/device-lifecycle/expected; if the change is deliberate, "
            "run scripts/update_golden.py and explain it in the commit message"
        )


def test_reruns_are_byte_identical(tmp_path: Path) -> None:
    """R8: same inputs and profile versions give byte-identical files."""
    a, b = tmp_path / "a", tmp_path / "b"
    for out in (a, b):
        write_reports(run(demo_inputs()).report, out, list(FORMATS))
    for name in ("findings.json", "report.md", "report.html"):
        assert (a / name).read_bytes() == (b / name).read_bytes()


def test_html_and_json_come_from_the_same_findings(tmp_path: Path) -> None:
    """R1: report.html is written by default and shows exactly the findings in findings.json."""
    out = _demo(tmp_path)
    data = json.loads((out / "findings.json").read_text())
    html = (out / "report.html").read_text()
    ids_html = re.findall(r'<article class="finding[^"]*" id="finding-([0-9a-f]{12})"', html)
    assert ids_html == [f["id"] for f in data["findings"]]
    rows_html = re.findall(r'<tr data-id="([0-9a-f]{12})"', html)
    assert rows_html == ids_html


def test_check_command_writes_html_by_default(tmp_path: Path) -> None:
    args = [
        "check",
        str(EXAMPLE / "analysis-uc2.xlsx"),
        "--out",
        str(tmp_path),
        "--register",
        str(EXAMPLE / "register.csv"),
        "--sources",
        str(EXAMPLE / "sources"),
    ]
    result = CliRunner().invoke(app, args)
    assert result.exit_code == 1  # errors found
    assert (tmp_path / "report.html").exists() and (tmp_path / "findings.json").exists()


def test_finding_ids_are_stable_links() -> None:
    """R7: IDs depend only on rule, sheet, cell and outcome."""
    data = json.loads((EXPECTED / "findings.json").read_text())
    html = (EXPECTED / "report.html").read_text()
    for f in data["findings"]:
        assert re.fullmatch(r"[0-9a-f]{12}", f["id"])
        assert f'id="finding-{f["id"]}"' in html
        assert f'href="#finding-{f["id"]}"' in html
    assert len({f["id"] for f in data["findings"]}) == len(data["findings"])


def test_report_names_the_run() -> None:
    """R9: tool, profile and Core versions, input names and SHA256 values."""
    data = json.loads((EXPECTED / "findings.json").read_text())
    html = (EXPECTED / "report.html").read_text()
    run_info = data["run"]
    assert f"csf-verify {run_info['tool_version']}" in html
    for p in run_info["profiles"]:
        assert p["id"] in html and p["version"] in html
    assert run_info["core"]["sha256"] in html
    for i in run_info["inputs"]:
        assert i["name"] in html and i["sha256"] in html


COMPLIANT = re.compile(r"\b(non-?)?compliant\b", re.IGNORECASE)


def test_no_compliance_verdict_wording() -> None:
    """R13: no "compliant" or "non-compliant" wording anywhere in the reports."""
    for name in ("report.html", "report.md", "findings.json"):
        assert not COMPLIANT.search((EXPECTED / name).read_text()), name


def test_nist_input_is_labeled(tmp_path: Path) -> None:
    """R13: a report on NIST's files says the input is NIST's."""
    result = run(
        RunInputs(
            analysis=InputFile.from_path(NIST_TEMPLATE),
            risk_register=InputFile.from_path(HALVERSTON / "Halverston_Risk_Register_v1.0.xlsx"),
        )
    )
    assert any(
        "NIST's official SP 1353 IPD example material" in n for n in result.report.run.notices
    )
    write_reports(result.report, tmp_path, ["html", "md"])
    for name in ("report.html", "report.md"):
        text = (tmp_path / name).read_text()
        assert "NIST&#39;s official SP 1353 IPD example material" in text or (
            "NIST's official SP 1353 IPD example material" in text
        )
        assert "Halverston Community Bank" in text
        assert not COMPLIANT.search(text)


def test_every_rule_fires_on_the_examples() -> None:
    """Each profile rule has at least one fixture that triggers it."""
    fired = {f.rule_id for f in run(demo_inputs()).report.findings}
    blank = run(RunInputs(analysis=InputFile.from_path(NIST_TEMPLATE)))
    fired |= {f.rule_id for f in blank.report.findings}
    rules = {r.spec.id for r in resolve(["csf-2.0", "sp1353-ipd.uc2"]).rules}
    assert rules - fired == set()


@pytest.mark.parametrize(
    "planted",
    [
        ("DE.CM-04", "csf-2.0.core.id-valid"),
        ("PR.PS-02", "sp1353-ipd.uc2.records-agree"),
        ("ID.RA-01", "sp1353-ipd.uc2.open-risk-not-control"),
        ("DE.CM-02", "sp1353-ipd.uc2.gap-vs-undetermined"),
        ("PR.AT-01", "sp1353-ipd.uc2.citation-required"),
    ],
)
def test_planted_mistakes_from_the_spec_are_caught(planted: tuple[str, str]) -> None:
    outcome, rule = planted
    found = {(f.location.outcome_id, f.rule_id) for f in run(demo_inputs()).report.findings}
    assert (outcome, rule) in found
