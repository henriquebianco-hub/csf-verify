from tests.helpers import analysis, ctx, row, run_check

PARAMS = {
    "columns": ["H"],
    "max_sentences": 2,
    "strip_prefixes": ["Strength", "Partial"],
    "strip_patterns": [r"\[[^\]]*\]", r"\(documented process; not observed\)"],
}


def _found(text: str) -> list[str]:
    return [
        f.message
        for f in run_check(ctx(analysis([row("GV.OC-01", H=text)])), "sentence_limit", PARAMS)
    ]


def test_two_sentences_pass() -> None:
    assert _found("Strength — Reviews run yearly. The CEO signs them [POL-A §2.1; INT-X].") == []


def test_three_sentences_fail() -> None:
    found = _found("Partial — One thing. Another thing. A third thing [INT-X].")
    assert len(found) == 1 and "3 sentences" in found[0]


def test_section_numbers_initials_and_abbreviations_do_not_end_a_sentence() -> None:
    text = (
        "Strength — Policy §2.1 applies to U.S. Army contracts, e.g. the fleet one. Staff "
        "confirm it [POL-A §4.2] (documented process; not observed)."
    )
    assert _found(text) == []


def test_blank_cell_has_no_sentences() -> None:
    assert _found("") == []
