"""Each rule's quote really sits in the prompt section its locator names.

``test_profiles.py`` checks that a quote appears somewhere in the pinned prompt. This checks the
weaker but useful claim that it is in the right CO-STAR section (Context, Objective, Style, Tone,
Audience or Response), so a quote cannot be filed against the wrong part of the prompt.
"""

from __future__ import annotations

import re

import pytest

from csf_verify.profiles import available_profiles, load_profile
from tests.conftest import ROOT

REFERENCE = ROOT / "reference" / "nist-sp1353-ipd"
HEADING = re.compile(
    r"^(?:#+\s*)?(CONTEXT|OBJECTIVE|STYLE|TONE|AUDIENCE|RESPONSE)\s*$", re.MULTILINE
)


def _sections(text: str) -> dict[str, str]:
    text = text.replace("\u200b", "")
    matches = list(HEADING.finditer(text))
    out: dict[str, str] = {}
    for i, match in enumerate(matches):
        end = matches[i + 1].start() if i + 1 < len(matches) else len(text)
        out[match.group(1).lower()] = text[match.end() : end]
    return out


def _norm(text: str) -> str:
    return " ".join(text.replace("\u200b", "").split())


@pytest.mark.parametrize("profile_id", sorted(available_profiles()))
def test_quote_is_in_the_locator_section(profile_id: str) -> None:
    profile = load_profile(profile_id)
    if not profile.source.file:
        pytest.skip("the profile does not quote a prompt file")
    sections = _sections((REFERENCE / profile.source.file).read_text("utf-8"))
    for rule in profile.rules:
        if rule.source.document and rule.source.document != profile.source.document:
            continue  # cites another document (the SP 1353 PDF, for example)
        if not rule.source.quote:
            continue
        first = re.split(r"[\s,;]", rule.source.locator.strip(), maxsplit=1)[0].lower()
        assert first in sections, (rule.id, rule.source.locator, sorted(sections))
        assert _norm(rule.source.quote) in _norm(sections[first]), (
            rule.id,
            first,
            rule.source.locator,
        )
