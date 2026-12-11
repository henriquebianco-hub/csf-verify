from tests.helpers import analysis, ctx, row, run_check

PARAMS = {"column": "Q", "level": "all", "kind_order": ["policy", "interview", "risk"]}


def test_ordered_citations_pass_and_unordered_fail() -> None:
    rows = [
        row("GV.OC-01", 2, Q="POL-A; INT-X; RR-01"),
        row("GV.OC-02", 3, Q="RR-01; POL-A; INT-X"),
        row("GV.OC-03", 4, Q="POL-A; POL-B"),
    ]
    found = run_check(ctx(analysis(rows)), "citation_order", PARAMS)
    assert [f.location.outcome_id for f in found] == ["GV.OC-02"]
    assert "lists POL-A (policy) after RR-01 (risk)" in found[0].message
