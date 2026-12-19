from tests.helpers import analysis, ctx, row, run_check

PARAMS = {
    "column": "L",
    "default": "Low",
    "cite_column": "Q",
    "kinds": ["policy", "risk"],
    "justify_column": "S",
    "label": "policy or risk entry",
}


def test_cited_default_or_justified_rows_pass() -> None:
    rows = [
        row("GV.OC-01", 2, L="High", Q="POL-A §1"),
        row("GV.OC-02", 3, L="Low", Q="INT-X"),
        row("GV.OC-03", 4, L="Medium", Q="INT-X", S="The board asked for it."),
        row("GV.OC-04", 5, L="", Q=""),
    ]
    assert run_check(ctx(analysis(rows)), "default_when_uncited", PARAMS) == []


def test_unsourced_row_above_the_default_fails() -> None:
    rows = [row("GV.OC-01", 2, L="Medium", Q="INT-X")]
    found = run_check(ctx(analysis(rows)), "default_when_uncited", PARAMS)
    assert len(found) == 1
    assert found[0].message == (
        "Column L for GV.OC-01 is Medium, but no policy or risk entry is cited in Column Q and "
        "Column S is blank; it is Low unless Column S justifies another value."
    )
