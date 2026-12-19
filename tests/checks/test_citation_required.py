from tests.helpers import UC2, analysis, ctx, row, run_check

PARAMS = {
    "columns": ["G", "H"],
    "exempt_prefixes": ["Undetermined", "Gap", "Not applicable"],
    "exempt_patterns": [r"(?i)^\s*(no|none)\b", r"(?i)\bsources? (are|is) silent\b"],
}


def test_cited_and_exempt_cells_pass() -> None:
    rows = [
        row(
            "GV.OC-01",
            2,
            G="Policy requires X [POL-ISP §2.1].",
            H="Strength — Done [INT-CISO; RR-007].",
        ),
        row(
            "GV.OC-02",
            3,
            G="No documented requirement found.",
            H="Undetermined — Sources are silent.",
        ),
        row("GV.OC-03", 4, G="None.", H="Gap — no policy and no practice evidence."),
    ]
    assert run_check(ctx(analysis(rows)), "citation_required", PARAMS) == []


def test_uncited_claim_fails() -> None:
    rows = [
        row(
            "GV.OC-01",
            2,
            G="Roles are defined for all staff.",
            H="Strength — All staff are trained.",
        )
    ]
    found = run_check(ctx(analysis(rows)), "citation_required", PARAMS)
    assert [f.location.column for f in found] == ["G", "H"]


def test_lookalike_key_is_not_a_citation() -> None:
    rows = [row("GV.OC-01", 2, G="See the POLICY-7 binder.")]
    assert len(run_check(ctx(analysis(rows)), "citation_required", PARAMS)) == 1


# The sp1353-ipd UC2 profile (audit F3): citation-required leaves out every cell that starts
# with an absence statement; absence-with-claim warns for one that goes on to another clause.
UC2_PARAMS = next(r.params for r in UC2.rules if r.id == "sp1353-ipd.uc2.citation-required")
MIXED_PARAMS = next(r.params for r in UC2.rules if r.id == "sp1353-ipd.uc2.absence-with-claim")


def test_whole_cell_absence_statements_stay_exempt() -> None:
    rows = [
        row(
            "GV.OC-01", 2, G="No documented requirement for this outcome was found in the sources."
        ),
        row("GV.OC-02", 3, G="None."),
        row("GV.OC-03", 4, G="The sources are silent on vendor offboarding."),
    ]
    assert run_check(ctx(analysis(rows)), "citation_required", UC2_PARAMS) == []
    assert run_check(ctx(analysis(rows)), "citation_required", MIXED_PARAMS) == []


def test_absence_followed_by_an_uncited_claim_is_reported() -> None:
    rows = [
        row(
            "GV.OC-01",
            2,
            G="No documented requirement exists; staff patch monthly without any policy authority.",
        ),
        row("GV.OC-02", 3, G="The sources are silent on this, but staff patch monthly."),
        row("GV.OC-03", 4, G="No policy covers this. Staff patch monthly."),
        row("GV.OC-04", 5, G="No policy exists, and staff patch monthly."),
        row("GV.OC-05", 6, G="Staff patch monthly."),
    ]
    found = run_check(ctx(analysis(rows)), "citation_required", UC2_PARAMS)
    assert [f.location.outcome_id for f in found] == ["GV.OC-05"]
    mixed = run_check(ctx(analysis(rows)), "citation_required", {**MIXED_PARAMS})
    assert [f.location.outcome_id for f in mixed] == [
        "GV.OC-01",
        "GV.OC-02",
        "GV.OC-03",
        "GV.OC-04",
    ]
    assert "states an absence and another statement" in mixed[0].message


def test_one_absence_clause_with_and_or_a_list_is_not_reported() -> None:
    rows = [
        row(
            "GV.OC-01",
            2,
            G="No policy, standard or procedure covers asset discovery and inventory.",
        ),
        row("GV.OC-02", 3, G="No MFA policy exists, and no exception process."),
        row("GV.OC-03", 4, G="Neither the policy nor the interviews mention it."),
    ]
    assert run_check(ctx(analysis(rows)), "citation_required", MIXED_PARAMS) == []


def test_only_patterns_and_message() -> None:
    params = {
        "columns": ["G"],
        "only_patterns": [r"(?i)^\s*no\b"],
        "exempt_patterns": [r"(?i)^\s*no\b[^;.]*\.?\s*$"],
        "message": "{where} for {outcome}: absence and claim.",
    }
    rows = [
        row("GV.OC-01", 2, G="No policy exists."),
        row("GV.OC-02", 3, G="No policy exists; staff patch monthly."),
        row("GV.OC-03", 4, G="Staff patch monthly."),
    ]
    found = run_check(ctx(analysis(rows)), "citation_required", params)
    assert [f.message for f in found] == ["Column G for GV.OC-02: absence and claim."]
