"""Every rule is documented, and every known prompt gap is listed for reviewers."""

from __future__ import annotations

from csf_verify.profiles import available_profiles, load_profile
from tests.conftest import ROOT

# The prompt requirements F8 lists as having no check. They must stay visible to reviewers.
KNOWN_GAPS = [
    "1 to 2 sentences",
    "separated by semicolons",
    "`Low` priority",
    "section granularity",
    "do not restate",
]


def test_known_limitations_lists_the_f8_gaps() -> None:
    text = (ROOT / "docs" / "guide" / "known-limitations.md").read_text("utf-8")
    for gap in KNOWN_GAPS:
        assert gap in text, gap


def test_known_limitations_lists_the_loader_edge_cases() -> None:
    text = (ROOT / "docs" / "guide" / "known-limitations.md").read_text("utf-8")
    assert "Formula cells without a cached value" in text
    assert "A title row above the header" in text


def test_every_rule_appears_in_its_generated_page() -> None:
    for profile_id in available_profiles():
        page = ROOT / "docs" / "rules" / f"{profile_id}.md"
        assert page.exists(), profile_id
        text = page.read_text("utf-8")
        for rule in load_profile(profile_id).rules:
            assert rule.id in text, (profile_id, rule.id)
