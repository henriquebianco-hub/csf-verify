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
