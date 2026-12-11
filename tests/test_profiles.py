"""Profiles load, validate, cite their sources and quote NIST's files exactly."""

from __future__ import annotations

import re

import pytest

from csf_verify.checks.registry import REGISTRY
from csf_verify.profiles import available_profiles, load_profile, resolve
from tests.conftest import ROOT

REFERENCE = ROOT / "reference" / "nist-sp1353-ipd"
PROFILE_IDS = sorted(available_profiles())


def _norm(text: str) -> str:
    return " ".join(text.replace("​", "").split())


@pytest.mark.parametrize("pid", PROFILE_IDS)
def test_profile_loads_and_rules_are_well_formed(pid: str) -> None:
    p = load_profile(pid)
    family = pid.split(".")[0]
    seen = set()
    for r in p.rules:
        assert r.id.startswith(family + "."), r.id
        assert r.id not in seen, f"duplicate rule id {r.id}"
        seen.add(r.id)
        assert r.check in REGISTRY, r.check
        _, params = REGISTRY[r.check]
        params.model_validate(r.params)
        assert r.source.locator, f"{r.id} has no source locator"


@pytest.mark.parametrize("pid", PROFILE_IDS)
def test_every_quote_appears_in_the_reference_file(pid: str) -> None:
    p = load_profile(pid)
    if not p.source.file:
        pytest.skip("profile does not quote a reference file")
    text = _norm((REFERENCE / p.source.file).read_text(encoding="utf-8"))
    for r in p.rules:
        if r.source.document and r.source.document != p.source.document:
            continue  # cites another document (for example the SP 1353 PDF)
        assert r.source.quote, f"{r.id} has no quote"
        assert _norm(r.source.quote) in text, f"{r.id}: quote not found in {p.source.file}"


@pytest.mark.parametrize("pid", PROFILE_IDS)
def test_reference_file_hash_matches_profile(pid: str) -> None:
    import hashlib

    p = load_profile(pid)
    if not p.source.file:
        pytest.skip("profile does not quote a reference file")
    data = (REFERENCE / p.source.file).read_bytes()
    assert hashlib.sha256(data).hexdigest() == p.source.file_sha256


def test_no_nist_strings_in_check_code() -> None:
    """Rules live in profiles: check modules hold no SP 1353 vocabulary."""
    banned = re.compile(
        r"Strength|Undetermined|POL-|RR-|INT-|documented process|GV\.OC|Current Polic"
        r"|Mandatory|Best practice applied|Not addressed|Partially addressed|HCB-|Target Polic"
    )
    for path in (ROOT / "src" / "csf_verify" / "checks").glob("*.py"):
        assert not banned.search(path.read_text(encoding="utf-8")), path.name


def test_merge_disables_and_overrides() -> None:
    from csf_verify.profiles import Profile, merge

    base = load_profile("sp1353-ipd.uc2")
    ext = Profile.model_validate(
        {
            "id": "ext.uc2",
            "version": "0.0.1",
            "title": "test extension",
            "layer": "extension",
            "source": {"document": "test"},
            "disable": ["sp1353-ipd.uc2.verification-present"],
            "rules": [
                {
                    "id": "ext.uc2.extra",
                    "title": "extra",
                    "check": "cell_not_blank",
                    "params": {"columns": ["I"]},
                    "severity": "info",
                    "source": {"locator": "x"},
                }
            ],
        }
    )
    run = merge([base, ext])
    ids = {r.spec.id: r for r in run.rules}
    assert "sp1353-ipd.uc2.verification-present" not in ids
    assert ids["ext.uc2.extra"].layer == "extension"


def test_resolve_needs_a_layout() -> None:
    from csf_verify.profiles import ProfileError

    with pytest.raises(ProfileError):
        resolve(["csf-2.0"])
    with pytest.raises(ProfileError):
        resolve(["no-such-profile"])
