"""The pure-Python similarity scores match RapidFuzz, so results are the same in the browser."""

from __future__ import annotations

import itertools
import random

import pytest
from rapidfuzz import fuzz

from csf_verify.core import load_core
from csf_verify.fuzzy import ratio, token_set_ratio

WORDS = ["policy", "risk", "register", "device", "standard", "plan", "v1.2", "the", "of", "a", ""]


def _random_text(rng: random.Random) -> str:
    return " ".join(rng.choice(WORDS) for _ in range(rng.randint(0, 7)))


@pytest.mark.parametrize("seed", range(20))
def test_scores_match_rapidfuzz_on_random_text(seed: int) -> None:
    rng = random.Random(seed)
    for _ in range(200):
        a, b = _random_text(rng), _random_text(rng)
        assert ratio(a, b) == pytest.approx(fuzz.ratio(a, b)), (a, b)
        assert token_set_ratio(a, b) == pytest.approx(fuzz.token_set_ratio(a, b)), (a, b)


def test_scores_match_rapidfuzz_on_core_text() -> None:
    texts = [e.text.lower() for e in load_core().elements][:60]
    for a, b in itertools.pairwise(texts):
        assert ratio(a, b) == pytest.approx(fuzz.ratio(a, b))
        assert token_set_ratio(a, b) == pytest.approx(fuzz.token_set_ratio(a, b))
