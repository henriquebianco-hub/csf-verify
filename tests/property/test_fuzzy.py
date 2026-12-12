"""Fuzzy similarity properties; the pure-Python scores back the Core-text and title checks."""

from __future__ import annotations

from hypothesis import assume, given, settings
from hypothesis import strategies as st

from csf_verify import fuzzy


@settings(max_examples=150)
@given(st.text(max_size=40), st.text(max_size=40))
def test_ratio_is_a_symmetric_score(a: str, b: str) -> None:
    score = fuzzy.ratio(a, b)
    assert 0 <= score <= 100
    assert score == fuzzy.ratio(b, a)


@settings(max_examples=100)
@given(st.text(max_size=40))
def test_ratio_is_100_for_identical_text(a: str) -> None:
    assert fuzzy.ratio(a, a) == 100


@settings(max_examples=100)
@given(st.text(max_size=40), st.text(max_size=40))
def test_token_set_ratio_is_a_score(a: str, b: str) -> None:
    assert 0 <= fuzzy.token_set_ratio(a, b) <= 100


@settings(max_examples=100)
@given(st.text(max_size=40))
def test_token_set_ratio_identity(a: str) -> None:
    assume(a.strip())
    assert fuzzy.token_set_ratio(a, a) == 100
