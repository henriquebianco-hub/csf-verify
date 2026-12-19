"""The vendored Core snapshot is pinned to, and derived from, NIST's CPRT export."""

from __future__ import annotations

import hashlib
import json
from collections import Counter

from csf_verify.core import load_catalog, load_core
from tests.conftest import ROOT

SNAPSHOT = ROOT / "src" / "csf_verify" / "core" / "data" / "csf-2.0.json"
EXPORT = ROOT / "reference" / "nist-csf-2.0" / "csf-2.0-cprt-export.json"


def _snapshot() -> dict:
    return json.loads(SNAPSHOT.read_text("utf-8"))


def test_snapshot_is_pinned_to_the_export_bytes() -> None:
    source = _snapshot()["source"]
    assert source["file"] == EXPORT.name
    assert source["sha256"] == hashlib.sha256(EXPORT.read_bytes()).hexdigest()


def test_core_counts_and_withdrawn_elements() -> None:
    snapshot = _snapshot()
    assert Counter(e["level"] for e in snapshot["elements"]) == {
        "function": 6,
        "category": 22,
        "subcategory": 106,
    }
    assert len(snapshot["withdrawn"]) == 91
    ids = [e["id"] for e in snapshot["elements"]]
    assert len(ids) == len(set(ids))


def test_category_order_matches_cswp_29() -> None:
    ids = load_core().ids()
    assert ids.index("DE.CM") < ids.index("DE.AE")


def test_every_element_text_matches_the_export() -> None:
    snapshot = _snapshot()
    raw = json.loads(EXPORT.read_text("utf-8"))["response"]["elements"]
    current = {
        e["element_identifier"]: e
        for e in raw["elements"]
        if e["element_type"] in ("function", "category", "subcategory")
    }
    for element in snapshot["elements"]:
        assert element["id"] in current
        assert " ".join(current[element["id"]]["text"].split()) == element["text"]


def test_withdrawn_elements_carry_a_reason() -> None:
    withdrawn = _snapshot()["withdrawn"]
    assert all(item["id"] and item["reason"] for item in withdrawn)
    assert {item["level"] for item in withdrawn} <= {"category", "subcategory"}


# --- Privacy Framework 1.0 (v1.3) ------------------------------------------------------------

PF_SNAPSHOT = ROOT / "src" / "csf_verify" / "core" / "data" / "privacy-framework-1.0.json"
PF_EXPORT = ROOT / "reference" / "nist-privacy-framework-1.0" / "pf-1.0-cprt-export.json"


def test_privacy_framework_snapshot_is_pinned_to_the_export_bytes() -> None:
    snapshot = json.loads(PF_SNAPSHOT.read_text("utf-8"))
    assert snapshot["source"]["file"] == PF_EXPORT.name
    assert snapshot["source"]["sha256"] == hashlib.sha256(PF_EXPORT.read_bytes()).hexdigest()
    readme = (PF_EXPORT.parent / "README.md").read_text("utf-8")
    assert snapshot["source"]["sha256"] in readme


def test_privacy_framework_counts_order_and_text_match_the_export() -> None:
    pf = load_catalog("privacy-framework-1.0")
    assert Counter(e.level for e in pf.elements) == {
        "function": 5,
        "category": 18,
        "subcategory": 100,
    }
    assert [e.id for e in pf.elements if e.level == "function"] == [
        "ID-P",
        "GV-P",
        "CT-P",
        "CM-P",
        "PR-P",
    ]
    raw = json.loads(PF_EXPORT.read_text("utf-8"))["response"]["elements"]
    texts = {e["element_identifier"]: " ".join(e["text"].split()) for e in raw["elements"]}
    assert all(texts[e.id] == e.text for e in pf.elements)
    assert pf.name == "Privacy Framework 1.0"
    assert pf.get("ID.IM-P1") is not None


def test_privacy_framework_ids_have_its_shape_and_no_csf_id_does() -> None:
    pf = load_catalog("privacy-framework-1.0")
    assert all(pf.claims(e.id) for e in pf.elements)
    assert not any(pf.claims(oid) for oid in load_core().ids())
    assert pf.claims("PR.DS-P9") and not pf.claims("PR.DS-09")
    assert not load_core().claims("GV.OC-01")  # the CSF snapshot has no other-catalog shape
