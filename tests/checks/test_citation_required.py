from tests.helpers import analysis, ctx, row, run_check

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
