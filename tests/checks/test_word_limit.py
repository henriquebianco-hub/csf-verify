from tests.helpers import analysis, ctx, row, run_check

PARAMS = {
    "columns": ["H"],
    "max_words": 5,
    "strip_prefixes": ["Strength"],
    "strip_patterns": [r"\[[^\]]*\]", r"\(documented process; not observed\)"],
}


def test_within_limit_passes() -> None:
    rows = [
        row(
            "GV.OC-01",
            H="Strength — one two three four five [INT-A; POL-B §2] "
            "(documented process; not observed)",
        )
    ]
    assert run_check(ctx(analysis(rows)), "word_limit", PARAMS) == []


def test_over_limit_fails() -> None:
    rows = [row("GV.OC-01", H="Strength — one two three four five six")]
    found = run_check(ctx(analysis(rows)), "word_limit", PARAMS)
    assert len(found) == 1 and "6 words" in found[0].message
