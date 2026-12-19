"""selection_covered: every outcome a community profile selects is in the Target Profile."""

from __future__ import annotations

import io
from typing import Any

import openpyxl
import pytest

from csf_verify.loaders import InputFile
from csf_verify.loaders.tabular import TableError
from csf_verify.profiles import load_profile
from tests.conftest import ROOT
from tests.helpers import analysis, ctx, row, run_check

TEMPLATE = (
    ROOT
    / "reference"
    / "nist-csf-2.0-community-profile"
    / "CSF_2-0_community_profile_template_draft.xlsx"
)
RULE = next(
    r for r in load_profile("sp1353-ipd.uc3").rules if r.id == "sp1353-ipd.uc3.community-coverage"
)
PARAMS: dict[str, Any] = dict(RULE.params)

TARGET = analysis(
    [
        row("GV.OC-01", 4, C="yes"),
        row("GV.OC-02", 5, C="no"),
        row("GV.OC-03", 6, C=""),
        row("GV.OC-04", 7, C="Yes — the community expects it"),
    ]
)


def _csv(text: str, name: str = "community.csv") -> InputFile:
    return InputFile(name, text.encode("utf-8"))


def _template(priorities: dict[str, str], name: str = "") -> InputFile:
    """NIST's pinned template with some Priority cells (and the profile name) filled in."""
    wb = openpyxl.load_workbook(TEMPLATE)
    for r in wb["Community Profile"].iter_rows(min_row=2):
        if r[0].value in priorities:
            r[2].value = priorities[r[0].value]
    if name:
        wb["Profile Metadata"]["C2"] = name
    buf = io.BytesIO()
    wb.save(buf)
    return InputFile("community-profile.xlsx", buf.getvalue())


def _run(cp: InputFile, a: Any = TARGET) -> list[Any]:
    return run_check(ctx(a, community_profile=cp), "selection_covered", PARAMS)


def test_without_a_community_profile_nothing_runs() -> None:
    assert run_check(ctx(TARGET), "selection_covered", PARAMS) == []


def test_template_selections_are_read_by_priority() -> None:
    cp = _template(
        {"GV.OC-01": "High", "GV.OC-02": "Moderate", "GV.OC-03": "No", "GV.OC-04": "1"},
        name="Fleet profile",
    )
    found = _run(cp)
    assert [(f.location.outcome_id, f.location.column) for f in found] == [("GV.OC-02", "C")]
    assert found[0].message == (
        "The community profile 'Fleet profile' selects GV.OC-02 (priority Moderate), but "
        "Column C says 'no', so the Target Profile does not include it."
    )
    assert found[0].evidence == "no"


def test_not_included_and_blank_priorities_are_not_selected() -> None:
    cp = _template({"GV.OC-01": "High", "GV.OC-02": "Not Included"})
    assert _run(cp) == []  # GV.OC-03 (blank C) has a blank priority: not selected


def test_blank_column_c_and_missing_rows_are_reported() -> None:
    cp = _csv("CSF 2.0 Core,Priority\nGV.OC-03,High\nGV.OC-05,Low\nGV.OC-01,\n")
    found = _run(cp)
    assert [(f.location.outcome_id, f.location.column) for f in found] == [
        ("GV.OC-03", "C"),
        ("GV.OC-05", None),
    ]
    assert "Column C is blank" in found[0].message
    assert found[1].message == (
        "The community profile 'community' selects GV.OC-05 (priority Low), but the Target "
        "Profile has no row for it."
    )


def test_a_list_without_priorities_selects_every_outcome() -> None:
    cp = _csv("Priority (recommended),CSF 2.0 Core\n,GV.OC-01\n,GV.OC-02\n")
    found = _run(cp)
    assert [f.location.outcome_id for f in found] == ["GV.OC-02"]
    assert "(priority" not in found[0].message


def test_ids_outside_the_core_are_named_once() -> None:
    cp = _csv("CSF 2.0 Core,Priority\nID.IM-P99,High\nGV.OC-01,High\nPR.AC-01,High\n")
    found = _run(cp)
    assert len(found) == 1
    assert found[0].location.outcome_id is None
    assert "2 outcome ID(s)" in found[0].message
    assert "not CSF 2.0 or Privacy Framework 1.0 outcomes" in found[0].message
    assert "ID.IM-P99, PR.AC-01" in found[0].message


def test_privacy_framework_outcomes_are_checked_like_csf_outcomes() -> None:
    """v1.3 (known limitation F14): the Genomic Data profile selects Privacy Framework 1.0
    outcomes; the Target Profile must include them like CSF outcomes."""
    target = analysis(
        [
            row("GV.OC-01", 4, C="yes"),
            row("ID.IM-P1", 140, C="yes"),
            row("ID.IM-P2", 141, C="no"),
        ]
    )
    cp = _csv("CSF 2.0 Core,Priority\nGV.OC-01,High\nID.IM-P1,High\nID.IM-P2,High\nCT.DM-P1,Low\n")
    found = run_check(ctx(target, community_profile=cp), "selection_covered", PARAMS)
    assert [f.location.outcome_id for f in found] == ["ID.IM-P2", "CT.DM-P1"]
    assert "Column C says 'no'" in found[0].message
    assert "has no row for it" in found[1].message


def test_without_the_catalog_privacy_framework_ids_are_unknown() -> None:
    params = {k: v for k, v in PARAMS.items() if k != "catalogs"}
    cp = _csv("CSF 2.0 Core,Priority\nID.IM-P1,High\nGV.OC-01,High\n")
    found = run_check(ctx(TARGET, community_profile=cp), "selection_covered", params)
    assert len(found) == 1 and "ID.IM-P1" in found[0].message


def test_header_names_match_at_the_start_ignoring_case_and_spacing() -> None:
    cp = _csv("x\n  csf 2.0   core , PRIORITY  (recommended)\nGV.OC-02,High\n")
    assert [f.location.outcome_id for f in _run(cp)] == ["GV.OC-02"]


def test_a_file_without_the_id_header_is_an_input_error() -> None:
    with pytest.raises(TableError, match=r"CSF 2\.0 Core"):
        _run(_csv("Outcome,Priority\nGV.OC-01,High\n"))


def test_an_empty_list_is_an_input_error() -> None:
    with pytest.raises(TableError, match="lists no outcome IDs"):
        _run(_csv("CSF 2.0 Core,Priority\n"))


def test_the_blank_template_selects_every_outcome() -> None:
    """NIST's template lists all 134 outcomes with no priority, so read as a plain list it
    selects them all: a Target Profile that excludes one is reported."""
    cp = InputFile("template.xlsx", TEMPLATE.read_bytes())
    found = _run(cp)
    assert {f.location.outcome_id for f in found} >= {"GV.OC-02", "GV.OC-03", "GV.SC-01"}
