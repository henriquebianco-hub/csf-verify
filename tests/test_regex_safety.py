"""User-supplied patterns must not be able to hang the process on one cell."""

from __future__ import annotations

import re

import pytest
import yaml

from csf_verify.config import load_org_config_bytes
from csf_verify.profiles import available_profiles, load_profile
from csf_verify.regex_safety import problem
from tests.conftest import ROOT

EXAMPLE = ROOT / "examples" / "device-lifecycle"


@pytest.mark.parametrize(
    "pattern",
    [r"(a+)+$", r"(\w+)*", r"([a-z]+)+", r"(?:[0-9]+){2,}", r"(.+)+"],
)
def test_catastrophic_patterns_are_rejected(pattern: str) -> None:
    assert problem(pattern) is not None


@pytest.mark.parametrize(
    "pattern",
    [
        r"\bPOL-[A-Z0-9]+(?:-[A-Z0-9]+)*",
        r"(?:[a-z]+-)*",
        r"(?:POL|RR|INT)-\d+",
        r"\bFSR-[A-Z]{2,3}-[0-9]{2}",
        r"(?:-?[A-Z0-9]+)+",
    ],
)
def test_safe_patterns_are_accepted(pattern: str) -> None:
    assert problem(pattern) is None


def test_oversized_pattern_is_rejected() -> None:
    assert "longer than" in (problem("a" * 3000) or "")


def test_profiles_use_safe_patterns() -> None:
    for profile_id in available_profiles():
        profile = load_profile(profile_id)
        for kind, pattern in (profile.citations.patterns if profile.citations else {}).items():
            assert problem(pattern) is None, (profile_id, kind)


def test_example_org_configs_use_safe_patterns() -> None:
    for path in EXAMPLE.rglob("*.yaml"):
        raw = yaml.safe_load(path.read_text("utf-8")) or {}
        for kind, pattern in (raw.get("citations") or {}).get("patterns", {}).items():
            assert problem(pattern) is None, (path.name, kind)
        for check in raw.get("record_checks", []):
            assert problem(check["claim_pattern"]) is None, path.name


def test_invalid_citation_pattern_is_an_input_error() -> None:
    with pytest.raises(ValueError, match="backtrack"):
        load_org_config_bytes(b"citations:\n  patterns:\n    policy: '(a+)+$'\n")


def test_invalid_claim_pattern_is_an_input_error() -> None:
    data = b"""
organization: x
record_checks:
  - id: x
    description: x
    record_set: inventory
    columns: [G]
    claim_pattern: "(a+)+$"
    field: support_end
    op: date_on_or_after
    value: "2026-01-01"
"""
    with pytest.raises(ValueError, match="backtrack"):
        load_org_config_bytes(data)


def test_oversized_citation_pattern_is_an_input_error() -> None:
    pattern = "a" * 2500
    data = f"citations:\n  patterns:\n    policy: '{pattern}'\n".encode()
    with pytest.raises(ValueError, match="longer than"):
        load_org_config_bytes(data)


def test_regex_still_compiles() -> None:
    # The guard must not reject a plain pattern or change what re.compile accepts.
    assert re.compile(r"\bPOL-[A-Z0-9]+\b").search("POL-ISP")
    assert problem(r"\bPOL-[A-Z0-9]+\b") is None
