from __future__ import annotations

import json
from pathlib import Path

from typer.testing import CliRunner

from csf_verify import __version__
from csf_verify.cli import app
from tests.conftest import EXAMPLE

runner = CliRunner()


def test_fail_on_controls_exit_code(tmp_path: Path) -> None:
    analysis = str(EXAMPLE / "analysis-uc2.xlsx")
    assert (
        runner.invoke(
            app, ["check", analysis, "--out", str(tmp_path), "--fail-on", "none"]
        ).exit_code
        == 0
    )
    assert runner.invoke(app, ["check", analysis, "--out", str(tmp_path)]).exit_code == 1


def test_format_selection(tmp_path: Path) -> None:
    r = runner.invoke(
        app,
        [
            "check",
            str(EXAMPLE / "analysis-uc2.xlsx"),
            "--out",
            str(tmp_path),
            "--format",
            "json",
            "--fail-on",
            "none",
        ],
    )
    assert r.exit_code == 0
    assert sorted(p.name for p in tmp_path.iterdir()) == ["findings.json"]
    r = runner.invoke(app, ["check", str(EXAMPLE / "analysis-uc2.xlsx"), "--format", "pdf"])
    assert r.exit_code == 2


def test_report_rerenders_from_json(tmp_path: Path) -> None:
    r = runner.invoke(
        app, ["report", str(EXAMPLE / "expected" / "findings.json"), "--out", str(tmp_path)]
    )
    assert r.exit_code == 0, r.output
    assert (tmp_path / "report.html").read_bytes() == (
        EXAMPLE / "expected" / "report.html"
    ).read_bytes()
    assert (tmp_path / "report.md").read_bytes() == (
        EXAMPLE / "expected" / "report.md"
    ).read_bytes()


def test_profiles_and_rules_commands() -> None:
    r = runner.invoke(app, ["profiles", "list"])
    assert "sp1353-ipd.uc2" in r.output
    r = runner.invoke(app, ["rules", "explain", "sp1353-ipd.uc2.open-risk-not-control"])
    assert "An open risk item corroborates a gap, not a control." in r.output
    assert runner.invoke(app, ["rules", "explain", "nope"]).exit_code == 2
    assert "csf-verify" in runner.invoke(app, ["version"]).output


def test_input_problem_gives_one_clear_message_and_exit_2(tmp_path: Path) -> None:
    bad = tmp_path / "not-an-analysis.csv"
    bad.write_text("a,b\n1,2\n", encoding="utf-8")
    r = runner.invoke(app, ["check", str(bad), "--out", str(tmp_path / "out")])
    assert r.exit_code == 2
    assert "could not check not-an-analysis.csv" in r.output
    assert "csf-verify/guide/troubleshooting/" in r.output
    assert "Traceback" not in r.output
    assert not (tmp_path / "out").exists()


def test_unknown_use_case_is_a_usage_error(tmp_path: Path) -> None:
    r = runner.invoke(app, ["check", str(EXAMPLE / "analysis-uc2.xlsx"), "--use-case", "uc9"])
    assert r.exit_code == 2


def test_rules_without_their_inputs_are_reported_as_not_run(tmp_path: Path) -> None:
    """A check that could not run must say so in every report, never pass silently."""
    r = runner.invoke(
        app,
        ["check", str(EXAMPLE / "analysis-uc2.xlsx"), "--out", str(tmp_path), "--fail-on", "none"],
    )
    assert r.exit_code == 0
    report = json.loads((tmp_path / "findings.json").read_text("utf-8"))
    assert report["run"]["not_run"] == [
        {
            "missing": ["--sources"],
            "partial": False,
            "rule_id": "sp1353-ipd.uc2.cited-section-exists",
        },
        {
            "missing": ["--risk-register"],
            "partial": False,
            "rule_id": "sp1353-ipd.uc2.open-risk-not-control",
        },
        {
            "missing": ["record_checks in --org-config"],
            "partial": False,
            "rule_id": "sp1353-ipd.uc2.records-agree",
        },
        {
            "missing": ["--register"],
            "partial": False,
            "rule_id": "sp1353-ipd.uc2.register-matches-sources",
        },
    ]
    html = (tmp_path / "report.html").read_text("utf-8")
    md = (tmp_path / "report.md").read_text("utf-8")
    sarif = json.loads((tmp_path / "findings.sarif").read_text("utf-8"))
    for text in (html, md):
        assert "Checks not run" in text
        assert "Did not run: needs --risk-register." in text
    notes = sarif["runs"][0]["invocations"][0]["toolConfigurationNotifications"]
    assert [n["associatedRule"]["id"] for n in notes] == [
        i["rule_id"] for i in report["run"]["not_run"]
    ]


def test_version_option() -> None:
    r = CliRunner().invoke(app, ["--version"])
    assert r.exit_code == 0 and r.output.strip() == f"csf-verify {__version__}"
