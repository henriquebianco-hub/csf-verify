"""citation_in_sources: cited sections, controls and risks exist in the source documents."""

from __future__ import annotations

from csf_verify.checks.context import Missing
from csf_verify.checks.registry import missing_inputs
from csf_verify.loaders import InputFile
from csf_verify.loaders.document import load_document
from csf_verify.loaders.sources import load_sources
from csf_verify.models import Analysis
from csf_verify.profiles import CitationsSpec, load_profile
from tests.helpers import ctx, run_check

LAYOUT = load_profile("sp1353-ipd.uc1").layout
CITES = CitationsSpec(
    patterns={
        "section": r"(?P<id>\b(?:Security Policy|Device Standard))\s*§\s*(?P<locator>[0-9.]*[0-9])",
        "control": r"(?P<id>\bDS-[A-Z]{2}-[0-9]{2})\b",
        "risk": r"(?P<id>\bR-[0-9]{2})\b",
    }
)
SOURCES = load_sources(
    [
        InputFile("security-policy.md", b"# Security Policy\n\n## 3. Risk\n\n3.2 Appetite.\n"),
        InputFile("standard.md", b"# Device Standard\n\nDS-CF-01 Harden devices.\n"),
        InputFile("risks.csv", b"id,title\nR-01,Firmware\n"),
    ]
)
PARAMS = {"level": "category", "columns": ["E"], "section_kinds": ["section"]}


def _analysis(evidence: str) -> Analysis:
    assert LAYOUT is not None
    text = f"# R\n\n## 3. GV evaluation\n\n### GV.OC\n\nStatus: Aligned\n\n{evidence}\n"
    return load_document(InputFile("r.md", text.encode()), LAYOUT)


def _messages(evidence: str) -> list[str]:
    c = ctx(_analysis(evidence), sources=SOURCES, layout=LAYOUT, citations=CITES)
    return [f.message for f in run_check(c, "citation_in_sources", PARAMS)]


def test_real_citations_pass() -> None:
    assert _messages("Security Policy §3.2, Device Standard DS-CF-01 and R-01 agree.") == []


def test_section_heading_numbers_count() -> None:
    assert _messages("Security Policy §3 sets it.") == []


def test_made_up_section_control_and_risk() -> None:
    found = _messages("Security Policy §3.9, DS-CF-07 and R-42 agree.")
    assert found == [
        "The supporting evidence for GV.OC: 'Security Policy §3.9' cites section 3.9, which "
        "security-policy.md does not have.",
        "The supporting evidence for GV.OC: 'DS-CF-07' does not appear in any source file.",
        "The supporting evidence for GV.OC: 'R-42' does not appear in any source file.",
    ]


def test_document_not_among_the_sources() -> None:
    others = [s for s in SOURCES if s.path != "security-policy.md"]
    c = ctx(_analysis("Security Policy §3.2."), sources=others, layout=LAYOUT, citations=CITES)
    [f] = run_check(c, "citation_in_sources", PARAMS)
    assert "names a document that is not among the source files" in f.message


def test_needs_sources() -> None:
    c = ctx(_analysis("R-01."), layout=LAYOUT, citations=CITES)
    assert run_check(c, "citation_in_sources", PARAMS) == []
    assert missing_inputs("citation_in_sources", c, PARAMS) == [Missing(input="--sources")]


# --- register_kinds: keys from the analysis's own source register (Use Case 2) ---------------

UC2 = load_profile("sp1353-ipd.uc2")
UC2_SOURCES = load_sources(
    [
        InputFile(
            "Bank_Policy_Handbook_v1.0.md", b"# Policy Handbook\n\n## Access Control\n\nText.\n"
        ),
        InputFile(
            "Core_Banking_Requirements_v1.0.md", b"# Requirements\n\n## 3. Access\n\n3.1 Roles.\n"
        ),
    ]
)
UC2_PARAMS = {
    "columns": ["G"],
    "level": "subcategory",
    "register_kinds": ["policy"],
    "ids_in_sources": False,
}


def _uc2(g: str, register: dict[str, str]) -> list[str]:
    from csf_verify.models import RegisterEntry
    from tests.helpers import analysis, row

    a = analysis([row("PR.AA-05", G=g)], register=None)
    a = a.model_copy(
        update={
            "source_register": [
                RegisterEntry(id=k, title=v, row=n) for n, (k, v) in enumerate(register.items(), 2)
            ]
        }
    )
    c = ctx(a, sources=UC2_SOURCES, citations=UC2.citations)
    return [f.message for f in run_check(c, "citation_in_sources", UC2_PARAMS)]


REG = {
    "POL-01": "Policy: Bank Policy Handbook v1.0, all sections",
    "POL-02": "Standard | Core Banking System Security Requirements Specification",
    "POL-03": "Vendor contract (not supplied)",
}


def test_a_section_of_the_document_the_register_names_passes() -> None:
    assert _uc2("Requirements set roles [POL-02 §3.1; POL-02 §3].", REG) == []


def test_a_section_a_document_does_not_have_is_reported() -> None:
    (message,) = _uc2("Handbook requires reviews [POL-01 §7].", REG)
    assert "'POL-01 §7'" in message and "Bank_Policy_Handbook_v1.0.md" in message


def test_keys_without_a_locator_or_a_known_document_are_not_checked() -> None:
    assert _uc2("Handbook requires reviews [POL-01; POL-03 §2; POL-99 §1; INT-X].", REG) == []
