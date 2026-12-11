from tests.helpers import analysis, ctx, row, run_check


def test_citations_in_a_no_citation_column_are_reported() -> None:
    rows = [
        row("GV.OC-01", 2, N="Keep it [POL-A §1; RR-01]."),
        row("GV.OC-02", 3, N="Keep it."),
    ]
    found = run_check(
        ctx(analysis(rows)), "citation_absent", {"columns": ["N"], "level": "all", "reason": "Q."}
    )
    assert [f.location.outcome_id for f in found] == ["GV.OC-01"]
    assert "POL-A §1, RR-01" in found[0].message and found[0].message.endswith("Q.")


def test_kinds_limit_what_counts() -> None:
    rows = [row("GV.OC-01", 2, N="Keep it [RR-01].")]
    params = {"columns": ["N"], "level": "all", "kinds": ["policy"]}
    assert run_check(ctx(analysis(rows)), "citation_absent", params) == []
