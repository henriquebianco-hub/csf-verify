from tests.helpers import analysis, ctx, row, run_check


def test_resolving_citations_pass() -> None:
    rows = [row("GV.OC-01", G="Text [POL-A §3.2].", H="Partial — text [INT-X; RR-01].")]
    assert run_check(ctx(analysis(rows)), "citation_resolves", {"columns": ["G", "H"]}) == []


def test_unknown_citation_fails_once_per_id() -> None:
    rows = [row("GV.OC-01", H="Partial — text [INT-LEGAL; INT-LEGAL; INT-X].")]
    found = run_check(ctx(analysis(rows)), "citation_resolves", {"columns": ["G", "H"]})
    assert len(found) == 1 and "INT-LEGAL" in found[0].message


def test_missing_register_is_left_to_section_present() -> None:
    rows = [row("GV.OC-01", H="Partial — text [INT-LEGAL].")]
    assert (
        run_check(ctx(analysis(rows, register=None)), "citation_resolves", {"columns": ["H"]}) == []
    )
