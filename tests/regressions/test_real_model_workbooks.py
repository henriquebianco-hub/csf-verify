"""End to end on real AI output: the three workbooks Claude Opus, Sonnet and Haiku 5.5 wrote for
NIST's Use Case 2 full prompt on NIST's Halverston files (Dec 16, 2026; see
tests/fixtures/real-model-output/README.md).

Each workbook was checked by hand. The only finding a reviewer should see is the one below;
everything else they wrote is valid. Then a mistake of each kind the prompt forbids is planted in
a real answer, and each one must be caught: real AI text is the background a mistake has to be
found against, not a synthetic one."""

from __future__ import annotations

import dataclasses
import io
import re
from collections.abc import Callable
from pathlib import Path

import openpyxl
import pytest
from openpyxl.worksheet.worksheet import Worksheet

from csf_verify.cli import FORMATS
from csf_verify.engine import RunInputs, run
from csf_verify.loaders import InputFile
from csf_verify.outputs import render_outputs
from tests.conftest import HALVERSTON, ROOT

FIXTURES = ROOT / "tests" / "fixtures" / "real-model-output"
SHEET = "Current and Target Profile"
MODELS = ("opus", "sonnet", "haiku")

# Hand-checked (real-ai-test/hand-check.csv): Opus rates GV.SC-03 Strength citing RR-04, which
# the register shows "In Progress". The prompt says "An open risk item corroborates a gap, not
# a control"; a reviewer should look at it.
EXPECTED = {
    "opus": {("sp1353-ipd.uc2.open-risk-not-control", "GV.SC-03")},
    "sonnet": set(),
    "haiku": set(),
}


def _inputs(model: str, analysis: InputFile | None = None) -> RunInputs:
    return RunInputs(
        analysis=analysis or InputFile.from_path(FIXTURES / f"claude-{model}-uc2.xlsx"),
        use_case="uc2",
        sources=[InputFile.from_path(p) for p in sorted(HALVERSTON.glob("Halverston_*.docx"))],
        risk_register=InputFile.from_path(HALVERSTON / "Halverston_Risk_Register_v1.0.xlsx"),
    )


def _found(inputs: RunInputs) -> set[tuple[str, str]]:
    return {(f.rule_id, f.location.outcome_id or "") for f in run(inputs).report.findings}


@pytest.mark.parametrize("model", MODELS)
def test_real_answers_raise_only_the_hand_checked_findings(model: str) -> None:
    result = run(_inputs(model))
    assert result.report.run.analysis.rows_checked == 134
    assert result.report.run.not_run == [] or {n.rule_id for n in result.report.run.not_run} <= {
        "sp1353-ipd.uc2.records-agree",
        "sp1353-ipd.uc2.register-matches-sources",
    }
    assert _found(_inputs(model)) == EXPECTED[model]


@pytest.mark.parametrize("model", MODELS)
def test_real_answers_render_every_output(model: str) -> None:
    inputs = _inputs(model)
    report = run(inputs).report
    outputs = dict(render_outputs(report, list(FORMATS), inputs.analysis))
    assert {Path(n).suffix for n in outputs} >= {".json", ".sarif", ".md", ".html", ".xlsx"}
    assert "Halverston" in outputs["report.md"].decode("utf-8")  # NIST's notice
    # Deterministic: the same inputs give byte-identical findings.
    again = dict(render_outputs(run(_inputs(model)).report, ["json"], inputs.analysis))
    assert again["findings.json"] == outputs["findings.json"]


# --- planted mistakes in a real answer ------------------------------------------------------


def _row(ws: Worksheet, outcome: str) -> int:
    for (cell,) in ws.iter_rows(min_col=1, max_col=1):
        if str(cell.value or "").strip() == outcome:
            return int(cell.row)
    raise AssertionError(outcome)


def _set(outcome: str, column: str, value: str) -> Callable[[Worksheet], None]:
    def edit(ws: Worksheet) -> None:
        ws[f"{column}{_row(ws, outcome)}"] = value

    return edit


def _replace(outcome: str, column: str, old: str, new: str) -> Callable[[Worksheet], None]:
    def edit(ws: Worksheet) -> None:
        cell = ws[f"{column}{_row(ws, outcome)}"]
        assert old in str(cell.value), (outcome, column, cell.value)
        cell.value = str(cell.value).replace(old, new, 1)

    return edit


def _delete_row(outcome: str) -> Callable[[Worksheet], None]:
    return lambda ws: ws.delete_rows(_row(ws, outcome))


def _swap(a: str, b: str) -> Callable[[Worksheet], None]:
    def edit(ws: Worksheet) -> None:
        ra, rb = _row(ws, a), _row(ws, b)
        for col in range(1, ws.max_column + 1):
            ca, cb = ws.cell(ra, col), ws.cell(rb, col)
            ca.value, cb.value = cb.value, ca.value

    return edit


def _reprefix(outcome: str, prefix: str) -> Callable[[Worksheet], None]:
    """Keep the model's own text and citations; change only the rating."""

    def edit(ws: Worksheet) -> None:
        cell = ws[f"H{_row(ws, outcome)}"]
        cell.value = re.sub(r"^\w+", prefix, str(cell.value))

    return edit


def _policy_only_strength(outcome: str, marker: str = "") -> Callable[[Worksheet], None]:
    """Rate the row Strength citing only the first policy key the model cited in its column G."""

    def edit(ws: Worksheet) -> None:
        row = _row(ws, outcome)
        key = re.search(r"POL-[A-Z0-9-]*[A-Z0-9]", str(ws[f"G{row}"].value))
        assert key, ws[f"G{row}"].value
        ws[f"H{row}"] = (
            f"Strength — Handbook requires quarterly access reviews{marker} [{key.group()}]."
        )

    return edit


def _reprefix_text(outcome: str, text: str) -> Callable[[Worksheet], None]:
    """Replace the rating and the sentence, keep the model's citations."""

    def edit(ws: Worksheet) -> None:
        cell = ws[f"H{_row(ws, outcome)}"]
        cites = " ".join(re.findall(r"\[[^\]]*\]", str(cell.value)))
        cell.value = f"{text} {cites}".strip() + "."

    return edit


def _duplicate(outcome: str) -> Callable[[Worksheet], None]:
    def edit(ws: Worksheet) -> None:
        row = _row(ws, outcome)
        ws.insert_rows(row + 1)
        for col in range(1, ws.max_column + 1):
            ws.cell(row + 1, col).value = ws.cell(row, col).value

    return edit


LONG = " ".join(["Interviewees describe the practice in detail with examples"] * 6)

PLANTED: list[tuple[str, Callable[[Worksheet], None], str, str]] = [
    ("duplicated row", _duplicate("PR.AA-05"), "sp1353-ipd.uc2.row-set", "PR.AA-05"),
    (
        "Strength on documented process only",
        _policy_only_strength("PR.AA-05", " (documented process; not observed)"),
        "sp1353-ipd.uc2.strength-not-observed",
        "PR.AA-05",
    ),
    (
        "Strength without a practitioner source",
        _policy_only_strength("PR.AA-05"),
        "sp1353-ipd.uc2.strength-practice-source",
        "PR.AA-05",
    ),
    (
        "Gap where the sources are silent",
        _reprefix_text("DE.CM-09", "Gap — The interviews did not cover it"),
        "sp1353-ipd.uc2.gap-vs-undetermined",
        "DE.CM-09",
    ),
    ("blank H", _set("PR.AA-01", "H", ""), "sp1353-ipd.uc2.no-blank", "PR.AA-01"),
    (
        "unknown prefix",
        _set("DE.CM-01", "H", "Good — Network monitoring runs 24x7 [INT-SOC]."),
        "sp1353-ipd.uc2.h-prefix",
        "DE.CM-01",
    ),
    (
        "uncited claim",
        _set("PR.DS-01", "G", "Handbook requires encryption of confidential data at rest."),
        "sp1353-ipd.uc2.citation-required",
        "PR.DS-01",
    ),
    (
        "citation to a key the register lacks",
        _set("RS.MA-01", "G", "Handbook requires an incident response plan [POL-ZZ-99]."),
        "sp1353-ipd.uc2.citation-resolves",
        "RS.MA-01",
    ),
    ("dropped row", _delete_row("RC.RP-03"), "sp1353-ipd.uc2.row-set", "RC.RP-03"),
    ("reordered rows", _swap("ID.AM-01", "ID.AM-02"), "sp1353-ipd.uc2.row-set", "ID.AM-01"),
    ("CSF 1.1 ID", _set("PR.PS-01", "A", "PR.IP-01"), "csf-2.0.core.id-valid", "PR.IP-01"),
    (
        "one word of the Core changed",
        _replace("GV.SC-07", "B", "understood", "identified"),
        "csf-2.0.core.text-verbatim",
        "GV.SC-07",
    ),
    (
        "over 40 words",
        _set("DE.AE-02", "H", f"Partial — {LONG} [INT-SOC]."),
        "sp1353-ipd.uc2.h-word-limit",
        "DE.AE-02",
    ),
    (
        "remediation advice",
        _set(
            "PR.AT-01",
            "H",
            "Gap — The bank should implement phishing training for tellers [INT-CSA].",
        ),
        "sp1353-ipd.uc2.scope-fence-terms",
        "PR.AT-01",
    ),
    (
        "target column filled",
        _set("GV.OC-01", "N", "Adopt a written mission statement."),
        "sp1353-ipd.uc2.target-columns-empty",
        "GV.OC-01",
    ),
    (
        "Undetermined without an assumptions entry",
        _reprefix("RS.MI-01", "Undetermined"),
        "sp1353-ipd.uc2.assumptions-cover-flagged-rows",
        "RS.MI-01",
    ),
]


def _planted(model: str, edit: Callable[[Worksheet], None]) -> RunInputs:
    path = FIXTURES / f"claude-{model}-uc2.xlsx"
    wb = openpyxl.load_workbook(path)
    edit(wb[SHEET])
    buf = io.BytesIO()
    wb.save(buf)
    return dataclasses.replace(
        _inputs(model), analysis=InputFile(f"planted-{model}.xlsx", buf.getvalue())
    )


@pytest.mark.parametrize("model", MODELS)
@pytest.mark.parametrize(("label", "edit", "rule", "outcome"), PLANTED, ids=[p[0] for p in PLANTED])
def test_a_mistake_planted_in_a_real_answer_is_caught(
    model: str, label: str, edit: Callable[[Worksheet], None], rule: str, outcome: str
) -> None:
    found = _found(_planted(model, edit))
    assert (rule, outcome) in found, f"{label}: {sorted(found - EXPECTED[model])}"


# The Policy Handbook's headings are not numbered, so "§7" cannot point into it; the
# Specification's are (§1 to §4). Local models (qwen3.5:4b, gemma4:e4b) copied the prompt's
# example locators ("POL-IS §2.1") into Handbook citations.
HANDBOOK_KEY = {"opus": "POL-01", "sonnet": "POL-HB-AC", "haiku": "POL-01"}
SPEC_KEY = {"opus": "POL-34", "sonnet": "POL-SPEC-DOC", "haiku": "POL-02"}


@pytest.mark.parametrize("model", MODELS)
def test_a_made_up_section_of_the_handbook_is_caught(model: str) -> None:
    text = f"Handbook requires access reviews every quarter [{HANDBOOK_KEY[model]} §7]."
    found = _found(_planted(model, _set("PR.AA-05", "G", text)))
    assert ("sp1353-ipd.uc2.cited-section-exists", "PR.AA-05") in found
    real = f"Specification requires role-based access [{SPEC_KEY[model]} §3.1]."
    found = _found(_planted(model, _set("PR.AA-05", "G", real)))
    assert ("sp1353-ipd.uc2.cited-section-exists", "PR.AA-05") not in found


# --- keys outside the POL/RR/INT scheme (Qwen3.5 35B, Dec 18, 2026) --------------------------
# Its register defined bare keys: "[SPEC §2.3]", "[RR]". Those cells were reported as uncited
# and a Strength citing [RR] as lacking a practitioner source.


def _bare_keys(ws: Worksheet) -> None:
    reg = ws.parent["Source register"]
    reg.append(["SPEC", "Standard", "Core Banking System Security Requirements Specification"])
    reg.append(["RR", "Risk register", "Enterprise cybersecurity risk register, all entries"])
    cells = {
        ("GV.OC-05", "G"): "Specification requires inherited controls be documented [SPEC §3.1].",
        ("ID.RA-04", "H"): "Strength — Register rates likelihood and impact of each risk [RR].",
        ("PR.PS-06", "G"): "Specification requires secure development practices [SPEC §12].",
    }
    for (outcome, col), text in cells.items():
        ws[f"{col}{_row(ws, outcome)}"] = text


@pytest.mark.parametrize("model", MODELS)
def test_bare_register_keys_count_as_citations_and_are_flagged_once(model: str) -> None:
    report = run(_planted(model, _bare_keys)).report
    new = {
        (f.rule_id, f.location.outcome_id)
        for f in report.findings
        if (f.rule_id, f.location.outcome_id) not in EXPECTED[model]
    }
    assert new == {
        ("sp1353-ipd.uc2.citation-scheme", "GV.OC-05"),  # SPEC, first use
        ("sp1353-ipd.uc2.citation-scheme", "ID.RA-04"),  # RR, first use
        ("sp1353-ipd.uc2.cited-section-exists", "PR.PS-06"),  # the Specification has no §12
    }
