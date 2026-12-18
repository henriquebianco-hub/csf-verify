"""citation_scheme and register keys outside the citation patterns ("SPEC", "RR")."""

from __future__ import annotations

from csf_verify.loaders.analysis import parse_register
from csf_verify.models import RegisterEntry
from csf_verify.profiles import load_profile
from tests.helpers import analysis, ctx, row, run_check

UC2 = load_profile("sp1353-ipd.uc2")
PARAMS = {"columns": ["G", "H"], "level": "subcategory", "scheme": "POL-xx, RR-xx or INT-xx"}


def _ctx(*cells: tuple[str, str, str]):  # type: ignore[no-untyped-def]
    rows = [row(oid, n, **{col: text}) for n, (oid, col, text) in enumerate(cells, 2)]
    a = analysis(rows, register=None).model_copy(
        update={
            "source_register": [
                RegisterEntry(id="POL-01", title="Policy handbook", row=2),
                RegisterEntry(id="SPEC", title="Standard Core Banking Specification", row=3),
                RegisterEntry(id="RR", title="Risk register all entries", row=4),
                RegisterEntry(
                    id="CISO", title="Interview Chief Information Security Officer", row=5
                ),
            ]
        }
    )
    return ctx(a, citations=UC2.citations)


def test_register_keys_in_brackets_are_citations_of_the_kind_their_entry_names() -> None:
    c = _ctx(("GV.OC-01", "G", "Spec requires it [SPEC §2.3; POL-01]; staff agree [CISO; RR]."))
    found = [
        (x.target_id, x.kind, x.locator, x.in_scheme)
        for x in c.citations_in(c.analysis.rows[0].cell("G"), "G", 2)
    ]
    assert found == [
        ("SPEC", "policy", "2.3", False),
        ("POL-01", "policy", "", True),
        ("CISO", "interview", "", False),
        ("RR", "risk", "", False),
    ]


def test_register_keys_outside_brackets_are_not_citations() -> None:
    c = _ctx(("GV.OC-01", "G", "The CISO says the RR and SPEC are current."))
    assert c.citations_in(c.analysis.rows[0].cell("G"), "G", 2) == []
    assert run_check(c, "citation_required", {"columns": ["G"], "level": "subcategory"}) != []


def test_a_key_inside_a_longer_key_is_not_matched() -> None:
    c = _ctx(("GV.OC-01", "G", "Register entry [RR-04; SPEC-X]."))
    ids = [x.target_id for x in c.citations_in(c.analysis.rows[0].cell("G"), "G", 2)]
    assert ids == ["RR-04"]


def test_each_key_outside_the_scheme_is_reported_once_at_first_use() -> None:
    c = _ctx(
        ("GV.OC-01", "G", "Spec requires it [SPEC §2.3]."),
        ("GV.OC-02", "G", "Spec requires it [SPEC §3]."),
        ("GV.OC-03", "H", "Partial — Register shows it [RR; POL-01]."),
    )
    found = run_check(c, "citation_scheme", PARAMS)
    assert [(f.location.outcome_id, f.location.column) for f in found] == [
        ("GV.OC-01", "G"),
        ("GV.OC-03", "H"),
    ]
    assert "SPEC" in found[0].message and "POL-xx, RR-xx or INT-xx" in found[0].message
    assert run_check(c, "citation_required", {"columns": ["G", "H"], "level": "subcategory"}) == []


def test_parse_register_reads_bare_keys_but_not_headers() -> None:
    grid = [
        ["Source register"],
        ["ID", "Type", "Source"],
        ["POL-01", "Policy", "Handbook"],
        ["SPEC", "Standard", "Core Banking Specification"],
        ["RR", "Risk register", "All entries"],
        ["NOTE"],  # a key-shaped cell with no description
        ["Version notes", "text"],
    ]
    assert [e.id for e in parse_register(grid, UC2.citations)] == ["POL-01", "SPEC", "RR"]


def test_without_register_keys_bare_keys_are_not_read() -> None:
    from csf_verify.profiles import CitationsSpec

    plain = CitationsSpec(patterns=UC2.citations.patterns)
    grid = [["SPEC", "Standard", "Core Banking Specification"]]
    assert parse_register(grid, plain) == []
