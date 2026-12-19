from tests.helpers import analysis, ctx, row, run_check

PARAMS = {"column": "Q", "level": "all", "separator": ";", "same_kind_separators": [","]}


def test_semicolons_and_same_kind_commas_pass() -> None:
    rows = [
        row("GV.OC-01", 2, Q="POL-A; INT-X; RR-01"),
        row("GV.OC-02", 3, Q="POL-A §1, POL-B §2; RR-01"),
        row("GV.OC-03", 4, Q="POL-A"),
    ]
    assert run_check(ctx(analysis(rows)), "citation_separator", PARAMS) == []


def test_comma_between_kinds_or_no_separator_fails() -> None:
    rows = [
        row("GV.OC-01", 2, Q="POL-A, RR-01"),
        row("GV.OC-02", 3, Q="POL-A INT-X"),
    ]
    found = run_check(ctx(analysis(rows)), "citation_separator", PARAMS)
    assert [f.location.outcome_id for f in found] == ["GV.OC-01", "GV.OC-02"]
    assert "separates POL-A and RR-01 with ','" in found[0].message
    assert "with 'a space'" in found[1].message
