from tests.helpers import analysis, ctx, row, run_check

PARAMS = {
    "columns": ["P"],
    "level": "all",
    "max_words": 4,
    "noun": "role title",
    "forbid": [{"pattern": r"[.;]", "label": "contains sentence punctuation"}],
}


def test_short_titles_pass() -> None:
    rows = [row("GV.OC-01", 2, P="CISO, Fleet Operations Manager")]
    assert run_check(ctx(analysis(rows)), "list_items", PARAMS) == []


def test_prose_fails_on_length_and_punctuation() -> None:
    rows = [row("GV.OC-01", 2, P="The CISO reviews it every year.")]
    found = run_check(ctx(analysis(rows)), "list_items", PARAMS)
    assert len(found) == 2
    assert "role title of 6 words" in found[0].message
    assert found[1].message.endswith("has a role title that contains sentence punctuation.")
