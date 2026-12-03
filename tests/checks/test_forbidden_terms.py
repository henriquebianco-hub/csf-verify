from tests.helpers import analysis, ctx, row, run_check

PARAMS = {
    "columns": ["H"],
    "terms": [
        {"pattern": r"\bmaturity\b", "label": "a maturity score"},
        {"pattern": r"\brecommend(s|ed|ation)?\b", "label": "a remediation recommendation"},
    ],
}


def test_neutral_text_passes() -> None:
    rows = [row("GV.OC-01", H="Partial — Reviews happen yearly [INT-X].")]
    assert run_check(ctx(analysis(rows)), "forbidden_terms", PARAMS) == []


def test_out_of_scope_language_fails() -> None:
    rows = [row("GV.OC-01", H="Partial — Maturity level 2; we recommend automation [INT-X].")]
    found = run_check(ctx(analysis(rows)), "forbidden_terms", PARAMS)
    assert len(found) == 2
