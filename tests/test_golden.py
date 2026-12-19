"""Golden tests on the example pack (R1, R7, R8, R9, R13 and rule coverage)."""

from __future__ import annotations

import dataclasses
import json
import re
from pathlib import Path

import pytest
from typer.testing import CliRunner

from csf_verify.cli import FORMATS, app, write_reports
from csf_verify.engine import RunInputs, run
from csf_verify.examples import clean_example_inputs, demo_inputs
from csf_verify.loaders import InputFile
from csf_verify.profiles import load_profile, resolve
from tests.conftest import EXAMPLE, HALVERSTON, NIST_TEMPLATE
from tests.helpers import same_output

EXPECTED = EXAMPLE / "expected"
OUTPUTS = ("findings.json", "findings.sarif", "report.md", "report.html")


def _demo(tmp_path: Path) -> Path:
    result = CliRunner().invoke(app, ["demo", "--out", str(tmp_path)])
    assert result.exit_code == 0, result.output
    return tmp_path


def test_demo_reproduces_expected_reports(tmp_path: Path) -> None:
    out = _demo(tmp_path)
    for name in (*OUTPUTS, "analysis-uc2.annotated.xlsx"):
        assert same_output(out / name, EXPECTED / name), (
            f"{name} differs from examples/device-lifecycle/expected; if the change is deliberate, "
            "run scripts/update_golden.py and explain it in the commit message"
        )


def test_reruns_are_byte_identical(tmp_path: Path) -> None:
    """R8: same inputs and profile versions give byte-identical files."""
    a, b = tmp_path / "a", tmp_path / "b"
    for out in (a, b):
        write_reports(run(demo_inputs()).report, out, list(FORMATS))
    for name in OUTPUTS:
        assert (a / name).read_bytes() == (b / name).read_bytes()


def test_html_and_json_come_from_the_same_findings(tmp_path: Path) -> None:
    """R1: report.html is written by default and shows exactly the findings in findings.json."""
    out = _demo(tmp_path)
    data = json.loads((out / "findings.json").read_text("utf-8"))
    html = (out / "report.html").read_text("utf-8")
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
    data = json.loads((EXPECTED / "findings.json").read_text("utf-8"))
    html = (EXPECTED / "report.html").read_text("utf-8")
    for f in data["findings"]:
        assert re.fullmatch(r"[0-9a-f]{12}", f["id"])
        assert f'id="finding-{f["id"]}"' in html
        assert f'href="#finding-{f["id"]}"' in html
    assert len({f["id"] for f in data["findings"]}) == len(data["findings"])


def test_report_names_the_run() -> None:
    """R9: tool, profile and Core versions, input names and SHA256 values."""
    data = json.loads((EXPECTED / "findings.json").read_text("utf-8"))
    html = (EXPECTED / "report.html").read_text("utf-8")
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
    for name in ("report.html", "report.md", "findings.json", "findings.sarif"):
        assert not COMPLIANT.search((EXPECTED / name).read_text("utf-8")), name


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
        text = (tmp_path / name).read_text("utf-8")
        assert "NIST&#39;s official SP 1353 IPD example material" in text or (
            "NIST's official SP 1353 IPD example material" in text
        )
        assert "Halverston Community Bank" in text
        assert not COMPLIANT.search(text)


def _one_word_changed() -> RunInputs:
    """The clean UC2 example with two mistakes no example plants: GV.SC-07 worded as one public
    CSF 2.0 catalog words it ("identified" for "understood"), for csf-2.0.core.text-verbatim,
    a section the Information Security Policy does not have, for cited-section-exists, and a
    bare register key ("SPEC", as a local model wrote one), for citation-scheme."""
    import io

    import openpyxl

    inputs = clean_example_inputs("uc2")
    wb = openpyxl.load_workbook(io.BytesIO(inputs.analysis.data))
    ws = wb["Current and Target Profile"]
    cell = next(r[1] for r in ws.iter_rows() if r[0].value == "GV.SC-07")
    cell.value = str(cell.value).replace("understood", "identified")
    g = next(r[6] for r in ws.iter_rows() if r[0].value == "GV.OC-01")
    assert "[POL-ISP §2.1]" in str(g.value)
    g.value = str(g.value).replace("[POL-ISP §2.1]", "[POL-ISP §9.9]")
    wb["Source register"].append(["SPEC", "Customer security requirements", "standard"])
    g2 = next(r[6] for r in ws.iter_rows() if r[0].value == "GV.OC-02")
    g2.value = str(g2.value).replace("[POL-CUS §2]", "[SPEC]")
    assert "[SPEC]" in str(g2.value)
    buf = io.BytesIO()
    wb.save(buf)
    return dataclasses.replace(inputs, analysis=InputFile("planted.xlsx", buf.getvalue()))


def test_every_rule_fires_on_the_examples() -> None:
    """Each profile rule has at least one fixture that triggers it."""
    fired = {f.rule_id for f in run(demo_inputs()).report.findings}
    blank = run(RunInputs(analysis=InputFile.from_path(NIST_TEMPLATE)))
    fired |= {f.rule_id for f in blank.report.findings}
    fired |= {f.rule_id for f in run(_one_word_changed()).report.findings}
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


# --- Use Case 3 (Target State Profile) example ---------------------------------------------

UC3_EXPECTED = EXAMPLE / "uc3" / "expected"


def test_uc3_demo_reproduces_expected_reports(tmp_path: Path) -> None:
    result = CliRunner().invoke(app, ["demo", "--use-case", "uc3", "--out", str(tmp_path)])
    assert result.exit_code == 0, result.output
    for name in (*OUTPUTS, "analysis-uc3.annotated.xlsx"):
        assert same_output(tmp_path / name, UC3_EXPECTED / name), (
            f"{name} differs from examples/device-lifecycle/uc3/expected; if the change is "
            "deliberate, run scripts/update_golden.py and explain it in the commit message"
        )


def test_uc3_reruns_are_byte_identical(tmp_path: Path) -> None:
    a, b = tmp_path / "a", tmp_path / "b"
    for out in (a, b):
        write_reports(run(demo_inputs(use_case="uc3")).report, out, list(FORMATS))
    for name in OUTPUTS:
        assert (a / name).read_bytes() == (b / name).read_bytes()


def test_uc3_report_names_the_run_and_avoids_verdicts() -> None:
    data = json.loads((UC3_EXPECTED / "findings.json").read_text("utf-8"))
    html = (UC3_EXPECTED / "report.html").read_text("utf-8")
    assert data["run"]["use_case"] == "uc3"
    # 134 CSF rows with one Category row planted missing, and 4 Privacy Framework rows.
    assert data["run"]["analysis"]["rows_checked"] == 137
    for p in data["run"]["profiles"]:
        assert p["id"] in html and p["version"] in html
    for i in data["run"]["inputs"]:
        assert i["name"] in html and i["sha256"] in html
    for name in ("report.html", "report.md", "findings.json", "findings.sarif"):
        assert not COMPLIANT.search((UC3_EXPECTED / name).read_text("utf-8")), name


def test_uc3_demo_rejects_unknown_use_case(tmp_path: Path) -> None:
    result = CliRunner().invoke(app, ["demo", "--use-case", "uc9", "--out", str(tmp_path)])
    assert result.exit_code == 2


def test_every_uc3_rule_fires_on_the_examples() -> None:
    """Each UC3 rule has at least one fixture that triggers it."""
    fired = {f.rule_id for f in run(demo_inputs(use_case="uc3")).report.findings}
    blank = run(RunInputs(analysis=InputFile.from_path(NIST_TEMPLATE), use_case="uc3"))
    fired |= {f.rule_id for f in blank.report.findings}
    rules = {
        r.spec.id for r in resolve(["csf-2.0", "sp1353-ipd.uc3"]).rules if ".uc3." in r.spec.id
    }
    assert rules - fired == set()


def test_every_privacy_framework_rule_fires_on_the_uc3_example() -> None:
    fired = {f.rule_id for f in run(demo_inputs(use_case="uc3")).report.findings}
    rules = {r.id for r in load_profile("privacy-framework-1.0").rules}
    assert rules and rules - fired == set()


UC3_PLANTED = [
    ("ID.IM", "row-set"),
    ("PR.AT-02", "no-blank"),
    ("GV.OC-01", "untouched-columns"),
    ("GV.OC-04", "c-values"),
    ("PR.IR-02", "d-when-excluded"),
    ("DE.CM-09", "l-values"),
    ("PR.PS-02", "mandatory-floor"),
    ("PR.AA-01", "m-subcategory-blank"),
    ("RS.MA", "m-rollup-filled"),
    ("DE", "m-values"),
    ("ID.AM-02", "n-state"),
    ("DE.CM-02", "not-addressed-best-practice"),
    ("RS.MI-02", "best-practice-names-standard"),
    ("PR.DS-02", "n-no-citations"),
    ("GV.OC-02", "n-imperative"),
    ("GV.PO-01", "n-word-limit"),
    ("PR.PS-04", "o-word-limit"),
    ("ID.RA-01", "p-role-titles"),
    ("RS.MA-01", "tone-terms"),
    ("GV.RR-02", "q-citation-required"),
    ("PR.AA-03", "q-citation-order"),
    (None, "assumptions-sections"),
    ("RC.CO-04", "assumptions-cover-best-practice"),
    ("PR.PS-02", "records-agree"),
    ("DE.CM-06", "community-coverage"),
    ("PR.DS-11", "q-citation-separator"),
    ("GV.OC-01", "l-low-when-unsourced"),
    # Privacy Framework 1.0 rows (v1.3), after the CSF rows.
    ("PR.DS-P9", "privacy-framework-1.0.core.id-valid"),
    ("CT.DM-P1", "privacy-framework-1.0.core.text-matches"),
    ("ID.IM-P2", "privacy-framework-1.0.core.text-verbatim"),
    ("CT.DP-P2", "community-coverage"),
]


def test_uc3_planted_mistakes_are_caught_and_nothing_else() -> None:
    """Every planted mistake is caught, and the example raises no finding beyond them."""
    found = {
        (f.location.outcome_id, f.rule_id.removeprefix("sp1353-ipd.uc3."))
        for f in run(demo_inputs(use_case="uc3")).report.findings
    }
    assert found == set(UC3_PLANTED)


CLEAN = EXAMPLE / "clean"


@pytest.mark.parametrize("use_case", ["uc2", "uc3"])
def test_clean_examples_have_zero_findings_and_match_expected(
    tmp_path: Path, use_case: str
) -> None:
    """Every planted mistake corrected gives a clean report, with every check run."""
    inputs = clean_example_inputs(use_case)
    report = run(inputs).report
    assert report.findings == []
    assert report.run.not_run == []
    # The UC3 example adds 5 Privacy Framework 1.0 rows that its community profile selects.
    assert report.run.analysis.rows_checked == {"uc2": 134, "uc3": 139}[use_case]
    written = write_reports(report, tmp_path, list(FORMATS), inputs.analysis)
    expected = CLEAN / f"expected-{use_case}"
    for path in written:
        assert same_output(path, expected / path.name), path.name
