from tests.helpers import analysis, ctx, row, run_check

PARAMS = {
    "column": "H",
    "prefixes": ["Undetermined"],
    "markers": ["documented process; not observed"],
    "all_prefixes": ["Strength", "Partial", "Gap", "Undetermined"],
}


def _rows():  # type: ignore[no-untyped-def]
    return [
        row("GV.OC-01", 2, H="Undetermined — Sources are silent."),
        row("GV.OC-02", 3, H="Partial — Documented [POL-A] (documented process; not observed)."),
        row("GV.OC-03", 4, H="Strength — Observed [INT-X]."),
    ]


def test_listed_rows_pass() -> None:
    a = analysis(_rows(), assumptions=["GV.OC-01", "GV.OC-02"])
    assert run_check(ctx(a), "cross_reference", PARAMS) == []


def test_unlisted_rows_fail() -> None:
    found = run_check(ctx(analysis(_rows(), assumptions=[])), "cross_reference", PARAMS)
    assert [f.location.outcome_id for f in found] == ["GV.OC-01", "GV.OC-02"]
