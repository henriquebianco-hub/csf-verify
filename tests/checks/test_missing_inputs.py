"""Check types that need more than the analysis say what they were missing."""

from __future__ import annotations

from csf_verify.checks.context import Missing
from csf_verify.checks.registry import REGISTRY, missing_inputs
from csf_verify.config import OrgConfig, RecordCheck
from csf_verify.models import RegisterEntry, Source
from csf_verify.profiles import CitationsSpec
from tests.helpers import analysis, ctx, records

A = analysis([])
ORG_REGISTER = [RegisterEntry(id="POL-A", title="Policy", path="a.md", row=2)]


def _rc(record_set: str) -> RecordCheck:
    return RecordCheck(
        id=record_set,
        description="claim",
        record_set=record_set,
        columns=["H"],
        claim_pattern="x",
        field="f",
        op="equals",
        value="y",
    )


def test_analysis_only_check_types_never_miss_anything() -> None:
    needing = {
        "citation_in_sources",
        "citation_support",
        "cited_record_value",
        "record_consistency",
        "register_matches_sources",
        "risk_entry_as_evidence",
        "selection_covered",
    }
    for name in sorted(set(REGISTRY) - needing):
        assert missing_inputs(name, ctx(A), {}) == [], name


def test_risk_register() -> None:
    assert missing_inputs("risk_entry_as_evidence", ctx(A), {}) == [
        Missing(input="--risk-register")
    ]
    rr = records("risk", [{"id": "R-01", "status": "Open"}])
    assert missing_inputs("risk_entry_as_evidence", ctx(A, risk_register=rr), {}) == []


def test_register_and_sources() -> None:
    assert missing_inputs("register_matches_sources", ctx(A), {}) == [Missing(input="--register")]
    partial = missing_inputs("register_matches_sources", ctx(A, org_register=ORG_REGISTER), {})
    assert partial == [Missing(input="--sources", partial=True)]
    full = ctx(A, org_register=ORG_REGISTER, sources=[Source(id="a.md", path="a.md")])
    assert missing_inputs("register_matches_sources", full, {}) == []
    no_paths = ctx(A, org_register=ORG_REGISTER)
    assert missing_inputs("register_matches_sources", no_paths, {"check_paths": False}) == []


def test_cited_record_value_needs_its_record_set() -> None:
    params = {
        "column": "Q",
        "citation_kind": "policy",
        "record_set": "requirements",
        "field": "priority",
        "values": ["Top"],
        "target_column": "L",
        "target_values": ["Top"],
    }
    assert missing_inputs("cited_record_value", ctx(A), params) == [
        Missing(input="--records requirements.csv")
    ]
    reqs = {"requirements": records("requirements", [{"id": "POL-A", "priority": "Top"}])}
    assert missing_inputs("cited_record_value", ctx(A, records=reqs), params) == []


def test_record_consistency() -> None:
    assert missing_inputs("record_consistency", ctx(A), {}) == [
        Missing(input="record_checks in --org-config")
    ]
    org = OrgConfig(record_checks=[_rc("inventory"), _rc("suppliers")])
    assert missing_inputs("record_consistency", ctx(A, org=org), {}) == [
        Missing(input="--records inventory.csv"),
        Missing(input="--records suppliers.csv"),
    ]
    inv = {"inventory": records("inventory", [{"id": "D-1", "f": "y"}])}
    assert missing_inputs("record_consistency", ctx(A, org=org, records=inv), {}) == [
        Missing(input="--records suppliers.csv", partial=True)
    ]


def test_citation_checks_need_declared_keys() -> None:
    """With no citation key declared, a citation check can find no citation and would pass
    every row unchecked, so it is listed under Checks not run (audit F6)."""
    none = CitationsSpec()
    missing = [Missing(input="citations in --org-config")]
    for name in ("citation_required", "citation_absent", "citation_resolves"):
        assert missing_inputs(name, ctx(A, citations=none), {}) == missing, name
        assert missing_inputs(name, ctx(A), {}) == [], name
    order = {"column": "Q", "kind_order": ["requirement", "handbook"]}
    assert missing_inputs("citation_order", ctx(A, citations=none), order) == missing
    some = CitationsSpec(patterns={"requirement": r"(?P<id>FSR-\w+-\d+)"})
    assert missing_inputs("citation_order", ctx(A, citations=some), order) == []
    assert missing_inputs("citation_absent", ctx(A, citations=some), {"kinds": ["risk"]}) == missing


def test_community_profile() -> None:
    from csf_verify.loaders import InputFile

    assert missing_inputs("selection_covered", ctx(A), {}) == [Missing(input="--community-profile")]
    cp = InputFile("community.csv", b"CSF 2.0 Core\nGV.OC-01\n")
    assert missing_inputs("selection_covered", ctx(A, community_profile=cp), {}) == []
