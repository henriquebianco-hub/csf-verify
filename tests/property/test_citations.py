"""Citation parsing never crashes and only emits keys it found in the text."""

from __future__ import annotations

from hypothesis import given, settings
from hypothesis import strategies as st

from tests.helpers import analysis, ctx

C = ctx(analysis([]))


@settings(max_examples=150)
@given(st.text(max_size=120))
def test_citations_are_substrings_and_typed(text: str) -> None:
    for citation in C.citations_in(text, "H", 2):
        assert citation.raw in text
        assert citation.target_id
        assert citation.kind in C.citations.patterns


@settings(max_examples=100)
@given(st.text(max_size=80))
def test_citations_are_deterministic(text: str) -> None:
    assert C.citations_in(text, "H", 2) == C.citations_in(text, "H", 2)
