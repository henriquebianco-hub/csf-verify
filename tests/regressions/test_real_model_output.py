"""Cells taken from real model answers to NIST's Use Case 2 full prompt on NIST's Halverston
files (Dec 2026, Claude Opus/Sonnet/Haiku 5.5). Each gave a false alarm before the profile
changes in this commit; the planted mistakes that must still be caught are next to them."""

from __future__ import annotations

import re

import pytest

from csf_verify.profiles import load_profile

PROFILE = load_profile("sp1353-ipd.uc2")


def _rule(rule_id: str) -> dict:  # type: ignore[type-arg]
    rule = next(r for r in PROFILE.rules if r.id == rule_id)
    return rule.params


def _scope_hits(text: str) -> list[str]:
    return [
        t["label"]
        for t in _rule("sp1353-ipd.uc2.scope-fence-terms")["terms"]
        if re.search(t["pattern"], text, re.IGNORECASE)
    ]


@pytest.mark.parametrize(
    "text",
    [
        "Bank CISO's annual report must recommend program changes and the Board approves "
        "material changes [POL-05; POL-02].",
        "Partial — Annual independent audit validates remediation, but the committee sees "
        "closures not re-dating [INT-IA; INT-BOARD].",
        "Handbook requires risk mitigation to prioritize controls from the risk assessment and "
        "vulnerabilities to be prioritized using threat intelligence [POL-10; POL-47 RA-01].",
        "Handbook sets a recommended 4-hour vendor incident-notification term [POL-HB-SIA].",
        "POL-01 RA-5 requires remediation priority based on threat intelligence [POL-01 RA-5].",
        "Strength — Register ranks risks by exposure to inform response prioritization [RR-24].",
    ],
)
def test_policy_language_is_not_a_recommendation(text: str) -> None:
    assert _scope_hits(text) == []


@pytest.mark.parametrize(
    "text",
    [
        "Partial — Maturity level 2 for risk strategy [INT-CISO].",
        "Partial — Containment works; we recommend automating the playbook [INT-SOC].",
        "Gap — The bank should implement MFA for tellers [INT-CSA].",
        "Partial — High priority: close the vendor access gap [INT-VMC].",
    ],
)
def test_advice_is_still_flagged(text: str) -> None:
    assert _scope_hits(text) != []


def _exempt(text: str) -> bool:
    """Neither citation rule reports the cell: it is one absence statement (audit F3)."""
    return any(
        re.search(p, text) for p in _rule("sp1353-ipd.uc2.absence-with-claim")["exempt_patterns"]
    )


def test_sources_silent_statement_is_exempt() -> None:
    assert _exempt(
        "Sources silent: neither the Handbook nor the Specification sets any requirement to "
        "characterize strategic opportunities or positive risk."
    )
    assert _exempt("Neither the Handbook nor the Specification addresses positive risk.")


def test_absence_followed_by_a_claim_is_not_exempt() -> None:
    assert not _exempt("Sources silent: no policy; staff patch monthly.")
    assert not _exempt("Neither document covers it, but staff patch monthly.")


def test_named_register_keys_are_citations() -> None:
    assert PROFILE.citations is not None
    pattern = PROFILE.citations.patterns["risk"]
    assert re.search(pattern, "the Register methodology treats negative risk only. [RR-METH]")
    assert re.search(pattern, "[RR-04; INT-SOC]")


@pytest.mark.parametrize(
    ("text", "key"),
    [
        ("Partial — Staff confirm it [INT-T&P].", "INT-T&P"),  # gemma4:e4b, Dec 2026
        ("Partial — Register entry [RR-R&D].", "RR-R&D"),
        ("Handbook requires it [POL-HB-A&B §3].", "POL-HB-A&B"),
        ("Partial — Staff confirm it [INT-T].", "INT-T"),
        ("Partial — Staff confirm it [INT-T & P].", "INT-T"),
        ("Handbook requires it [POL-Procurement §35].", "POL-Procurement"),  # qwen3.5:9b
        ("Partial — Staff confirm it [INT-Ops-Lead].", "INT-Ops-Lead"),
    ],
)
def test_a_key_with_an_ampersand_or_lower_case_is_read_whole(text: str, key: str) -> None:
    """Gemma's "INT-T&P" was read as "INT-T" and qwen's "POL-Procurement" as "POL-P", so a
    finding named a key the model never wrote, and a register listing INT-T hid an
    unregistered INT-T&P."""
    found = [
        m.group("id") for p in PROFILE.citations.patterns.values() for m in re.finditer(p, text)
    ]
    assert found == [key]


def test_a_register_key_written_with_its_section_is_registered_under_the_key() -> None:
    """qwen3.5:9b's register lists "POL-IS §2.1 | Handbook, Section 2.1"; the key is POL-IS and
    the section is checked against the document like any cited section."""
    from csf_verify.loaders.analysis import parse_register

    grid = [["Citation ID", "Source"], ["POL-IS §2.1", "Handbook, Section 2.1"]]
    (entry,) = parse_register(grid, PROFILE.citations)
    assert entry.id == "POL-IS"
