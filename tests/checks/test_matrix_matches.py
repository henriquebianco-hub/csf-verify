"""matrix_matches: a written report's status table agrees with its body."""

from __future__ import annotations

from csf_verify.checks.context import CheckContext
from csf_verify.loaders import InputFile
from csf_verify.loaders.document import load_document
from csf_verify.profiles import load_profile
from tests.helpers import ctx, run_check

LAYOUT = load_profile("sp1353-ipd.uc1").layout
PARAMS = {"within": "GV", "values": ["Aligned", "Partial", "Misaligned", "Not addressed"]}
GV = ["GV.OC", "GV.RM", "GV.RR", "GV.PO", "GV.OV", "GV.SC"]


def _ctx(matrix_rows: list[tuple[str, str]] | None, body: str = "Partial") -> CheckContext:
    parts = ["# R", "## 3. GV evaluation"]
    for oid in GV:
        parts += [f"### {oid}", f"Status: {body}", "Evidence."]
    parts.append("## 6. Appendix: status matrix")
    if matrix_rows is not None:
        table = ["| Category | Status | Basis |", "| --- | --- | --- |"]
        table += [f"| {oid} | {status} | b |" for oid, status in matrix_rows]
        parts.append("\n".join(table))
    else:
        parts.append("No table here.")
    assert LAYOUT is not None
    analysis = load_document(InputFile("r.md", "\n\n".join(parts).encode()), LAYOUT)
    return ctx(analysis, layout=LAYOUT)


def test_matching_table_passes() -> None:
    assert run_check(_ctx([(oid, "Partial — b") for oid in GV]), "matrix_matches", PARAMS) == []


def test_missing_extra_duplicate_order_and_status() -> None:
    rows = [("GV.RM", "Partial"), ("GV.OC", "Partial"), ("GV.OC", "Partial"), ("ID.AM", "Partial")]
    rows += [("GV.RR", "Aligned"), ("GV.PO", "Partial"), ("GV.OV", "Partial")]
    messages = [f.message for f in run_check(_ctx(rows), "matrix_matches", PARAMS)]
    assert "The status matrix does not list GV.SC." in messages
    assert any("lists GV.OC out of order" in m for m in messages)
    assert any("lists GV.OC twice" in m for m in messages)
    assert any("ID.AM, which is not a GV Category" in m for m in messages)
    assert any("gives GV.RR the status 'Aligned'" in m and "'Partial'" in m for m in messages)


def test_section_without_a_table() -> None:
    [f] = run_check(_ctx(None), "matrix_matches", PARAMS)
    assert "has no table" in f.message
