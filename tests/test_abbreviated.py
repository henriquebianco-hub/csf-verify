"""The abbreviated-prompt profiles: selected with --prompt-variant abbreviated, separate from the
full-prompt baseline, and every rule fires on a fixture."""

from __future__ import annotations

from pathlib import Path

import pytest
from typer.testing import CliRunner

from csf_verify.cli import app
from csf_verify.engine import RunInputs, run
from csf_verify.examples import demo_inputs
from csf_verify.loaders import InputFile
from csf_verify.profiles import resolve
from tests.conftest import EXAMPLE, NIST_TEMPLATE

UC2_KEYS = b"""
assessment_date: 2026-11-16
citations:
  patterns:
    requirement: '(?P<id>\\bPOL-[A-Z]+)'
    risk: '(?P<id>\\bRR-[0-9]+)'
record_checks:
  - id: supported-firmware
    description: "all fleet devices run vendor-supported firmware"
    record_set: inventory
    columns: [G, H]
    claim_pattern: '\\ball (fleet )?(devices|gateways)\\b[^.]*\\bsupported\\b'
    field: support_end
    op: date_on_or_after
    value: "{assessment_date}"
"""


def _uc2() -> RunInputs:
    return RunInputs(
        analysis=InputFile.from_path(EXAMPLE / "analysis-uc2.xlsx"),
        prompt_variant="abbreviated",
        records=[InputFile.from_path(EXAMPLE / "inventory.csv")],
        org_config=InputFile("org.yaml", UC2_KEYS),
    )


def _uc3() -> RunInputs:
    base = demo_inputs(use_case="uc3")
    return RunInputs(
        analysis=base.analysis,
        use_case="uc3",
        prompt_variant="abbreviated",
        records=base.records,
        community_profile=base.community_profile,
        org_config=base.org_config,
    )


@pytest.mark.parametrize("use_case", ["uc2", "uc3"])
def test_variant_selects_only_the_abbreviated_rules(use_case: str) -> None:
    result = run(_uc2() if use_case == "uc2" else _uc3())
    assert result.report.run.prompt_variant == "abbreviated"
    assert [p.id for p in result.report.run.profiles] == [
        "csf-2.0",
        "privacy-framework-1.0",
        f"sp1353-ipd-abbreviated.{use_case}",
    ]
    assert not any(f.rule_id.startswith("sp1353-ipd.") for f in result.report.findings)


@pytest.mark.parametrize("use_case", ["uc2", "uc3"])
def test_every_abbreviated_rule_fires(use_case: str) -> None:
    pid = f"sp1353-ipd-abbreviated.{use_case}"
    fired = {f.rule_id for f in run(_uc2() if use_case == "uc2" else _uc3()).report.findings}
    blank = RunInputs(
        analysis=InputFile.from_path(NIST_TEMPLATE), use_case=use_case, prompt_variant="abbreviated"
    )
    fired |= {f.rule_id for f in run(blank).report.findings}
    thin_notes = RunInputs(
        analysis=InputFile.from_path(NIST_TEMPLATE),
        use_case=use_case,
        prompt_variant="abbreviated",
        assumptions=InputFile("notes.csv", b"(a) Outcomes with silent sources\n"),
    )
    fired |= {f.rule_id for f in run(thin_notes).report.findings}
    rules = {r.spec.id for r in resolve([pid]).rules}
    assert rules - fired == set()


def test_documented_differences() -> None:
    """UC2: no Undetermined prefix. UC3: citations inline in N, notes (a) to (c)."""
    uc2 = run(_uc2()).report.findings
    assert any(
        f.rule_id == "sp1353-ipd-abbreviated.uc2.h-prefix-set" and "Undetermined" in f.message
        for f in uc2
    )
    uc3 = run(_uc3()).report.findings
    inline = {f.location.outcome_id for f in uc3 if f.rule_id.endswith(".n-cites-inline")}
    assert "GV.OC-03" in inline  # cites ISP 2.3 in Q only, as the full prompt asks
    assert "PR.DS-02" not in inline  # cites FSR-DT-01 inline in N
    assert not any(f.rule_id.endswith(".assumptions-sections") for f in uc3)  # (e) not needed


def test_cli_prompt_variant(tmp_path: Path) -> None:
    r = CliRunner().invoke(
        app,
        [
            "check",
            str(EXAMPLE / "uc3" / "analysis-uc3.xlsx"),
            "--use-case",
            "uc3",
            "--prompt-variant",
            "abbreviated",
            "--out",
            str(tmp_path),
            "--format",
            "json",
        ],
    )
    assert r.exit_code == 1, r.output
    assert '"prompt_variant": "abbreviated"' in (tmp_path / "findings.json").read_text("utf-8")
