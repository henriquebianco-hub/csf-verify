"""The community-coverage rules read NIST's draft CSF 2.0 Community Profile template as pinned."""

from __future__ import annotations

import hashlib

import openpyxl
import pytest

from csf_verify.core import load_core
from csf_verify.profiles import load_profile
from tests.conftest import ROOT

FOLDER = ROOT / "reference" / "nist-csf-2.0-community-profile"
TEMPLATE = FOLDER / "CSF_2-0_community_profile_template_draft.xlsx"
SHA256 = "b1b5aa3ce2360296749db64645cbcc85cdc65350fab6600ea3703d58e41ad4e1"
PROFILES = ("sp1353-ipd.uc3", "sp1353-ipd-abbreviated.uc3")


def _rule(pid: str):  # type: ignore[no-untyped-def]
    return next(r for r in load_profile(pid).rules if r.id == f"{pid}.community-coverage")


def _norm(text: str) -> str:
    return " ".join(text.split())


def test_pinned_template_is_unchanged() -> None:
    assert hashlib.sha256(TEMPLATE.read_bytes()).hexdigest() == SHA256
    assert SHA256 in (FOLDER / "README.md").read_text("utf-8")


@pytest.mark.parametrize("pid", PROFILES)
def test_quote_appears_in_the_template(pid: str) -> None:
    wb = openpyxl.load_workbook(TEMPLATE)
    text = _norm(" ".join(str(c.value) for ws in wb for r in ws.iter_rows() for c in r if c.value))
    rule = _rule(pid)
    assert rule.layer == "extension"
    assert rule.source.quote and _norm(rule.source.quote) in text


@pytest.mark.parametrize("pid", PROFILES)
def test_params_name_the_template_sheets_and_headers(pid: str) -> None:
    p = _rule(pid).params
    wb = openpyxl.load_workbook(TEMPLATE)
    sheet = wb[p["sheet"]]
    header = [_norm(str(c.value or "")).lower() for c in sheet[1]]
    for key in ("id_headers", "priority_headers", "rationale_headers"):
        assert any(h.startswith(n.lower()) for n in p[key] for h in header), key
    meta = wb[p["name_sheet"]]
    assert p["name_header"] in [c.value for c in meta[1]]
    assert p["name_label"] in [str(c.value).strip() for c in meta["A"]]


def test_template_lists_the_whole_core_in_order() -> None:
    sheet = openpyxl.load_workbook(TEMPLATE)["Community Profile"]
    ids = [str(r[0].value).strip() for r in sheet.iter_rows(min_row=2) if r[0].value]
    assert ids == load_core().ids("all")
