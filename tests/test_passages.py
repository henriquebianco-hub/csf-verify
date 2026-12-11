"""Finding the passage a citation points to (csf_verify.passages)."""

from __future__ import annotations

from csf_verify.models import Citation, RegisterEntry, Source
from csf_verify.passages import MAX_PASSAGE, find_passage, lines_with_id, section_text

POLICY = """# Policy

## 3. Risk

3.1 Objectives are approved yearly.

3.2 Appetite: four hours.
3.2.1 Measured monthly.

3.3 Every risk is recorded.

## 4. Roles

4.1 The CEO is accountable.
"""


def _cite(raw: str, target: str, locator: str = "", kind: str = "policy") -> Citation:
    return Citation(raw=raw, kind=kind, target_id=target, locator=locator, column="G", row=2)


def test_numbered_paragraph_includes_its_subparagraphs_only() -> None:
    assert section_text(POLICY, "3.2") == "3.2 Appetite: four hours.\n3.2.1 Measured monthly."
    assert section_text(POLICY, "§3.1.") == "3.1 Objectives are approved yearly."


def test_section_runs_to_the_next_heading() -> None:
    text = section_text(POLICY, "3")
    assert text is not None and text.startswith("## 3. Risk") and "3.3 Every risk" in text
    assert "4.1" not in text


def test_named_section_and_missing_section() -> None:
    assert section_text(POLICY, "Roles") == "## 4. Roles\n\n4.1 The CEO is accountable."
    assert section_text(POLICY, "9.9") is None


def test_long_passages_are_cut() -> None:
    text = section_text("## 1. Big\n\n" + "word " * 2000, "1")
    assert text is not None and len(text) <= MAX_PASSAGE + 4 and text.endswith("[…]")


def test_csv_ids_come_with_the_header() -> None:
    src = Source(id="r", path="risks.csv", text="id,title\nR-01,Firmware\nR-02,Patching\n")
    assert lines_with_id(src, "R-02") == "id,title\nR-02,Patching"
    assert lines_with_id(src, "R-0") is None


def test_register_path_title_and_alias() -> None:
    sources = [
        Source(id="p", path="policy.md", text=POLICY),
        Source(id="n", path="notes.md", text="# Notes\n\nR-05 was approved by leadership.\n"),
        Source(id="r", path="risk-register.csv", text="id,title\nR-05,Outage\n"),
    ]
    by_path = [RegisterEntry(id="POL-ISP", title="x", path="docs/policy.md")]
    p = find_passage(_cite("POL-ISP §3.1", "POL-ISP", "3.1"), sources, by_path)
    assert p is not None and p.document == "policy.md" and p.text.startswith("3.1")
    by_title = [RegisterEntry(id="POL-ISP", title="Policy v3.2")]
    assert find_passage(_cite("POL-ISP §3.3", "POL-ISP", "3.3"), sources, by_title) is not None
    # An AI's register entry "RR-05: Risk register R-05" leads to the risk register first.
    alias = [RegisterEntry(id="RR-05", title="Risk register R-05")]
    q = find_passage(_cite("RR-05", "RR-05", kind="risk"), sources, alias)
    assert q is not None and q.document == "risk-register.csv"


def test_no_whole_documents_and_no_guessing() -> None:
    sources = [Source(id="p", path="policy.md", text=POLICY)]
    register = [RegisterEntry(id="POL-ISP", title="x", path="policy.md")]
    assert find_passage(_cite("POL-ISP", "POL-ISP"), sources, register) is None
    assert find_passage(_cite("POL-XX §3.1", "POL-XX", "3.1"), sources, register) is None


def test_document_kinds_name_the_document() -> None:
    sources = [Source(id="p", path="security-policy.md", text=POLICY)]
    c = _cite("Security Policy §3.2", "Security Policy", "3.2", kind="section")
    p = find_passage(c, sources, document_kinds=("section",))
    assert p is not None and p.text.startswith("3.2")
