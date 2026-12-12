"""`split_prefix` and `count_words` properties."""

from __future__ import annotations

from hypothesis import assume, given, settings
from hypothesis import strategies as st

from csf_verify.checks.context import split_prefix
from csf_verify.checks.word_limit import count_words

PREFIXES = ["Strength", "Partial", "Gap", "Undetermined", "Not applicable"]
PRINTABLE = st.characters(min_codepoint=32, max_codepoint=126)


@settings(max_examples=100)
@given(st.sampled_from(PREFIXES), st.text(max_size=30, alphabet=PRINTABLE))
def test_dash_prefix_round_trip(prefix: str, rest: str) -> None:
    assume(not rest or rest[0] not in ":—–- \t")
    got, tail = split_prefix(f"{prefix} — {rest}", PREFIXES)
    assert got == prefix
    assert tail == rest.strip()


@settings(max_examples=50)
@given(st.sampled_from(PREFIXES))
def test_prefix_alone(prefix: str) -> None:
    assert split_prefix(prefix, PREFIXES) == (prefix, "")


@settings(max_examples=50)
@given(st.sampled_from(PREFIXES), st.text(max_size=10, alphabet=PRINTABLE))
def test_case_insensitive(prefix: str, rest: str) -> None:
    got, _ = split_prefix(f"{prefix.lower()}: {rest}", PREFIXES)
    assert got == prefix


@settings(max_examples=100)
@given(st.text(max_size=30, alphabet=PRINTABLE))
def test_no_prefix_returns_the_lstripped_text(text: str) -> None:
    prefix, rest = split_prefix(text, PREFIXES)
    if prefix is None:
        assert rest == text.lstrip()


@settings(max_examples=100)
@given(st.text(max_size=60, alphabet=PRINTABLE))
def test_count_words_non_negative(text: str) -> None:
    assert count_words(text, [], []) >= 0


@settings(max_examples=100)
@given(st.text(max_size=60, alphabet=PRINTABLE))
def test_count_words_ignores_extra_whitespace(text: str) -> None:
    assert count_words(" ".join(text.split()), [], []) == count_words(text, [], [])


@settings(max_examples=100)
@given(st.text(max_size=60, alphabet=PRINTABLE))
def test_count_words_adds_one_for_a_new_word(text: str) -> None:
    assume(not text.endswith(" "))
    assert count_words(f"{text} x", [], []) == count_words(text, [], []) + 1
