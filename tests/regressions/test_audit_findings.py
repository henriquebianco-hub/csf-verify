"""Regression tests for the independent audit (F1-F14) and its corners.

Each test names the audit finding it locks in. Tests marked ``xfail`` are known gaps; they assert
the behaviour we want, so they flip to XPASS when the gap is fixed (``strict=False`` keeps the suite
green until then). Tests that assert a documented decision say so in the comment.
"""

from __future__ import annotations

import dataclasses
from collections import Counter
from pathlib import Path

import pytest

from csf_verify.core import level_of
from csf_verify.engine import run
from csf_verify.examples import demo_inputs, example_dir, example_inputs
from tests.helpers import analysis, ctx, row, run_check
from tests.regressions.helpers import (
    SHEET,
    add_row,
    at,
    by_rule,
    clean_analysis,
    row_map,
    run_analysis,
    set_cell,
    sheet,
)


def _fill_from(target, source, columns: str) -> None:
    source_rows = row_map(source)
    for outcome, target_row in row_map(target).items():
        if outcome not in source_rows:
            continue
        for column in columns:
            value = source[f"{column}{source_rows[outcome]}"].value
            if value not in (None, ""):
                target[f"{column}{target_row}"] = value


# --- F1: combined Current + Target workbook -------------------------------------------------


def test_f1_combined_workbook_reports_one_summary(tmp_path: Path) -> None:
    """F1: the 209/692 per-cell warnings collapse to one sheet-level warning."""
    uc3 = clean_analysis("uc3", tmp_path)
    _, source = sheet(example_dir() / "clean" / "analysis-uc2-clean.xlsx", data_only=True)
    wb, ws = sheet(uc3)
    _fill_from(ws, source, "EFGHIJK")
    wb.save(uc3)

    findings = run_analysis("uc3", uc3).report.findings
    hits = by_rule(findings, "untouched-columns")
    assert len(hits) == 1
    assert hits[0].location.row is None
    assert "cannot tell existing content" in hits[0].message

    uc2 = clean_analysis("uc2", tmp_path)
    _, source = sheet(example_dir() / "clean" / "analysis-uc3-clean.xlsx", data_only=True)
    wb, ws = sheet(uc2)
    _fill_from(ws, source, "LMNOPQ")
    wb.save(uc2)

    hits = by_rule(run_analysis("uc2", uc2).report.findings, "target-columns-empty")
    assert len(hits) == 1


# --- F2: bare Column H prefix ---------------------------------------------------------------


def test_f2_bare_h_prefix_is_an_error(tmp_path: Path) -> None:
    p = clean_analysis("uc2", tmp_path)
    wb, ws = sheet(p)
    prefixes = {
        "GV.OC-01": "Gap",
        "GV.OC-02": "Undetermined",
        "GV.OC-03": "Partial",
        "GV.OC-04": "Strength",
    }
    for outcome, prefix in prefixes.items():
        set_cell(ws, outcome, "H", prefix)
    wb.save(p)

    hits = by_rule(run_analysis("uc2", p).report.findings, "h-prefix")
    assert {f.location.outcome_id for f in hits} == set(prefixes)


# --- F3: citation exemptions ----------------------------------------------------------------


def _uc2_with_g(tmp_path: Path, text: str) -> Path:
    p = clean_analysis("uc2", tmp_path)
    wb, ws = sheet(p)
    set_cell(ws, "GV.OC-01", "G", text)
    wb.save(p)
    return p


def test_f3_semicolon_claim_is_reported(tmp_path: Path) -> None:
    p = _uc2_with_g(tmp_path, "No documented requirement exists; staff patch monthly.")
    findings = run_analysis("uc2", p).report.findings
    assert len(at(by_rule(findings, "citation-required"), "GV.OC-01", "G")) == 1


@pytest.mark.xfail(strict=False, reason="F3: a claim joined with a comma/'and' is still exempt")
def test_f3_comma_and_claim_is_reported(tmp_path: Path) -> None:
    p = _uc2_with_g(tmp_path, "No documented requirement exists, and staff patch monthly.")
    findings = run_analysis("uc2", p).report.findings
    assert len(at(by_rule(findings, "citation-required"), "GV.OC-01", "G")) == 1


@pytest.mark.xfail(strict=False, reason="F3: a second absence clause is now reported")
def test_f3_two_clause_absence_is_not_reported(tmp_path: Path) -> None:
    p = _uc2_with_g(tmp_path, "No policy exists; practice is unverified.")
    findings = run_analysis("uc2", p).report.findings
    assert at(by_rule(findings, "citation-required"), "GV.OC-01", "G") == []


@pytest.mark.xfail(strict=False, reason="P2: the exemption regex crosses a newline")
def test_f3_claim_after_newline_is_reported(tmp_path: Path) -> None:
    p = _uc2_with_g(tmp_path, "No policy exists\nstaff patch monthly.")
    findings = run_analysis("uc2", p).report.findings
    assert len(at(by_rule(findings, "citation-required"), "GV.OC-01", "G")) == 1


# --- F4: UC3 epistemic state matched as a substring -----------------------------------------


def _uc3_with_n(tmp_path: Path, text: str) -> Path:
    p = clean_analysis("uc3", tmp_path)
    wb, ws = sheet(p)
    set_cell(ws, "GV.OC-01", "N", text)
    wb.save(p)
    return p


@pytest.mark.xfail(strict=False, reason="F4: 'addressed' as a verb satisfies n-state")
def test_f4_prose_addressed_is_not_a_state(tmp_path: Path) -> None:
    p = _uc3_with_n(tmp_path, "Implement controls so that identified gaps are addressed.")
    assert len(by_rule(run_analysis("uc3", p).report.findings, "n-state")) == 1


@pytest.mark.xfail(strict=False, reason="F4: prose 'not addressed' is treated as the state")
def test_f4_prose_not_addressed_is_not_the_state(tmp_path: Path) -> None:
    p = _uc3_with_n(tmp_path, "Document why some risks are not addressed by the current policy.")
    findings = run_analysis("uc3", p).report.findings
    assert [f for f in findings if f.location.outcome_id == "GV.OC-01"] == []


# --- F5: note (a) differs between the full and abbreviated UC3 profiles ---------------------


@pytest.mark.xfail(strict=False, reason="F5: the full and abbreviated note (a) disagree")
def test_f5_note_a_full_matches_abbreviated() -> None:
    a = analysis(
        [
            row(
                "PR.AT-02",
                2,
                N="Partially addressed — Train staff. Best practice applied: NIST SP 800-50.",
            )
        ],
        sections={"assumptions": True},
    )
    c = ctx(a)
    full = run_check(
        c,
        "cross_reference",
        {
            "column": "N",
            "level": "all",
            "markers": ["Not addressed"],
            "section": "assumptions",
            "label": "assumptions",
            "match": "text",
        },
    )
    abbreviated = run_check(
        c,
        "cross_reference",
        {
            "column": "N",
            "level": "all",
            "markers": ["best practice"],
            "section": "assumptions",
            "label": "assumptions",
            "match": "text",
        },
    )
    assert len(full) == len(abbreviated) == 1


# --- F6: checks not run when citation keys are absent ---------------------------------------


def test_f6_citation_rules_are_listed_when_keys_absent() -> None:
    inputs = dataclasses.replace(example_inputs("uc3"), org_config=None)
    result = run(inputs)
    missing = {item.rule_id: item.missing for item in result.report.run.not_run}
    for rule_id in (
        "sp1353-ipd.uc3.mandatory-floor",
        "sp1353-ipd.uc3.n-no-citations",
        "sp1353-ipd.uc3.q-citation-order",
        "sp1353-ipd.uc3.q-citation-required",
    ):
        assert "citations in --org-config" in missing[rule_id], rule_id


# --- F7: records-agree is labeled extension -------------------------------------------------


def test_f7_records_agree_is_extension() -> None:
    result = run(demo_inputs())
    rule = result.report.rules["sp1353-ipd.uc2.records-agree"]
    assert rule.layer == "extension"
    hits = by_rule(result.report.findings, "records-agree")
    assert hits and all(f.layer == "extension" for f in hits)


# --- F11: template-compliant excluded outcomes (documented decision) -------------------------


def test_f11_template_compliant_exclusions_uc3_are_errors(tmp_path: Path) -> None:
    """F11: csf-verify follows the prompt; the FAQ documents the template difference."""
    p = clean_analysis("uc3", tmp_path)
    wb, ws = sheet(p)
    set_cell(ws, "PR.IR-02", "C", "no")
    set_cell(ws, "PR.IR-02", "D", "Excluded from this profile.")
    for column in "LMNOPQ":
        set_cell(ws, "PR.IR-02", column, None)
    set_cell(ws, "PR.IR-03", "C", None)
    set_cell(ws, "PR.IR-03", "D", "Not included in this profile.")
    for column in "LMNOPQ":
        set_cell(ws, "PR.IR-03", column, None)
    wb.save(p)

    assert len(by_rule(run_analysis("uc3", p).report.findings, "no-blank")) == 11


def test_f11_template_compliant_exclusions_uc2_are_errors(tmp_path: Path) -> None:
    p = clean_analysis("uc2", tmp_path)
    wb, ws = sheet(p)
    set_cell(ws, "GV.SC-02", "C", "no")
    set_cell(ws, "GV.SC-02", "D", "Excluded from this profile.")
    set_cell(ws, "GV.SC-02", "G", None)
    set_cell(ws, "GV.SC-02", "H", None)
    set_cell(ws, "GV.SC-03", "C", None)
    set_cell(ws, "GV.SC-03", "G", None)
    set_cell(ws, "GV.SC-03", "H", None)
    wb.save(p)

    assert len(by_rule(run_analysis("uc2", p).report.findings, "no-blank")) == 4


# --- F12: an informative reference in Q (documented decision) -------------------------------


def test_f12_informative_reference_in_q_is_an_error(tmp_path: Path) -> None:
    """F12: Q is for the prompt's citation keys; the FAQ says to put NIST IRs in Notes."""
    p = clean_analysis("uc3", tmp_path)
    wb, ws = sheet(p)
    set_cell(ws, "GV.OC-01", "Q", "SP 800-53 AC-2")
    wb.save(p)

    assert len(by_rule(run_analysis("uc3", p).report.findings, "q-citation-required")) == 1


# --- F13: non-CSF IDs that start with a CSF ID ----------------------------------------------


def test_f13_privacy_framework_id_is_read_whole(tmp_path: Path) -> None:
    p = clean_analysis("uc2", tmp_path)
    wb, ws = sheet(p)
    for outcome, r in list(row_map(ws).items()):
        if level_of(outcome) in ("function", "category"):
            ws[f"A{r}"] = None
    add_row(
        ws,
        A="ID.IM-P1",
        B="Privacy Framework outcome added by the Genomic Data community profile.",
        G="Privacy policy requires the practice [POL-ISP §9.1].",
        H="Strength — The privacy office confirms it [INT-CISO].",
    )
    wb.save(p)

    findings = run_analysis("uc2", p).report.findings
    assert [f.rule_id for f in findings] == ["csf-2.0.core.id-valid"]
    assert findings[0].location.outcome_id == "ID.IM-P1"
    assert "not a CSF outcome identifier" in findings[0].message


# --- F14: organization-specific Subcategories (documented decision) --------------------------


def test_f14_extra_subcategories_are_errors(tmp_path: Path) -> None:
    """F14: non-CSF rows are errors, as the community-profiles guide now says."""
    p = clean_analysis("uc3", tmp_path)
    wb, ws = sheet(p)
    for outcome in ("PR.AA-99", "ORG-01"):
        add_row(
            ws,
            A=outcome,
            B="Sector-specific outcome.",
            C="yes",
            L="Medium",
            N=f"Addressed — Maintain the outcome {outcome}.",
            O="The outcome is reviewed every year.",
            P="CISO",
            Q="None — sector guidance",
        )
    wb.save(p)

    counts = Counter(f.rule_id for f in run_analysis("uc3", p).report.findings)
    assert counts == {
        "csf-2.0.core.id-valid": 2,
        "sp1353-ipd.uc3.row-set": 1,
    }


# --- F9/F11/F12 documentation ---------------------------------------------------------------


def test_docs_state_the_prompt_template_and_core_provenance() -> None:
    from tests.conftest import ROOT

    faq = (ROOT / "docs" / "guide" / "faq.md").read_text("utf-8")
    assert "Excluded outcomes" in faq
    assert "Column Q" in faq
    profile = (ROOT / "profiles" / "csf-2.0" / "profile.yaml").read_text("utf-8")
    assert "CPRT export" in profile
    assert "until the CPRT export is confirmed" not in profile


# Keep the SHEET import meaningful: the helper uses it; a typo in a test path is a clear failure.
def test_sheet_constant_matches_the_template() -> None:
    assert SHEET == "Current and Target Profile"
