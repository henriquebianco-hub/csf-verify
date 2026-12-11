from tests.helpers import analysis, ctx, row, run_check

PARAMS = {
    "column": "H",
    "prefixes": ["Undetermined"],
    "markers": ["documented process; not observed"],
    "all_prefixes": ["Strength", "Partial", "Gap", "Undetermined"],
}


def _rows():  # type: ignore[no-untyped-def]
    return [
        row("GV.OC-01", 2, H="Undetermined — Sources are silent."),
        row("GV.OC-02", 3, H="Partial — Documented [POL-A] (documented process; not observed)."),
        row("GV.OC-03", 4, H="Strength — Observed [INT-X]."),
    ]


def test_listed_rows_pass() -> None:
    a = analysis(_rows(), assumptions=["GV.OC-01", "GV.OC-02"])
    assert run_check(ctx(a), "cross_reference", PARAMS) == []


def test_unlisted_rows_fail() -> None:
    found = run_check(ctx(analysis(_rows(), assumptions=[])), "cross_reference", PARAMS)
    assert [f.location.outcome_id for f in found] == ["GV.OC-01", "GV.OC-02"]


def test_text_match_finds_ids_anywhere_in_the_section() -> None:
    from csf_verify.models import Section

    rows = [
        row("GV.OC-01", 2, N="Not addressed — none. Best practice applied: x."),
        row("GV.OC-02", 3, N="Not addressed — none."),
        row("GV.OC", 4, N="Not addressed — roll-up."),
        row("GV.OC-03", 5, N="Addressed — Keep it."),
    ]
    a = analysis(rows)
    text = "(a) No explicit target\n(a) | GV.OC-01 | NIST\nsee GV.OC-021 and GV.OC-02x"
    sec = Section(name="assumptions", sheet="Notes", present=True, text=text)
    a = a.model_copy(update={"sections": {"assumptions": sec}})
    params = {"column": "N", "level": "all", "markers": ["Not addressed"], "match": "text"}
    found = run_check(ctx(a), "cross_reference", params)
    assert [f.location.outcome_id for f in found] == ["GV.OC-02", "GV.OC"]
    missing = a.model_copy(update={"sections": {}})
    assert run_check(ctx(missing), "cross_reference", params) == []
