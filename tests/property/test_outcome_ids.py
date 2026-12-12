"""`parse_outcome_id` keeps the leading identifier whole and is idempotent."""

from __future__ import annotations

import pytest
from hypothesis import given, settings
from hypothesis import strategies as st

from csf_verify.core import load_core, parse_outcome_id

CORE = frozenset(load_core().ids())

EXAMPLES = [
    "",
    " ",
    "GV",
    "GV.OC",
    "GV.OC-01",
    "GV.OC-01:",
    "GV.OC-01 — text",
    "GV.OC-01. text",
    "GV.OC-01.Text",
    "GV.OC-01.2",
    "GV.OC-01a",
    "GV.OC-01\ttext",
    "ID.IM-P1",
    "ID.IM-P1: text",
    "ID.AM-1",
    "PR.IP-12",
    "PR.AA-99",
    "gv.oc-01",
    "  GV.OC-01  ",
]


@settings(max_examples=100)
@given(st.text(max_size=40))
def test_keeps_the_leading_token_whole(text: str) -> None:
    out = parse_outcome_id(text)
    stripped = text.strip()
    assert stripped.startswith(out)
    if out != stripped and out in CORE:
        rest = stripped[len(out) :]
        assert rest
        assert not rest[0].isalnum()
        assert rest[0] not in "_-"
    assert parse_outcome_id(out) == out


@settings(max_examples=100)
@given(st.sampled_from(sorted(CORE)))
def test_core_id_round_trips(outcome: str) -> None:
    assert parse_outcome_id(outcome) == outcome


@given(st.text(max_size=40))
def test_always_idempotent(text: str) -> None:
    out = parse_outcome_id(text)
    assert parse_outcome_id(out) == out


@pytest.mark.parametrize("text", EXAMPLES)
def test_known_examples_are_idempotent(text: str) -> None:
    out = parse_outcome_id(text)
    assert parse_outcome_id(out) == out
