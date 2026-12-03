from tests.helpers import analysis, ctx, row, run_check

ALL = ["Strength", "Partial", "Gap", "Undetermined"]


def test_forbid_contains() -> None:
    params = {
        "column": "H",
        "prefixes": ["Strength"],
        "all_prefixes": ALL,
        "forbid_contains": ["not observed"],
    }
    rows = [
        row("GV.OC-01", 2, H="Strength — Backups run [POL-A] (documented process; not observed)."),
        row("GV.OC-02", 3, H="Partial — Backups run [POL-A] (documented process; not observed)."),
    ]
    found = run_check(ctx(analysis(rows)), "prefix_constraint", params)
    assert [f.location.outcome_id for f in found] == ["GV.OC-01"]


def test_require_citation_kinds() -> None:
    params = {
        "column": "H",
        "prefixes": ["Strength"],
        "all_prefixes": ALL,
        "require_citation_kinds": ["interview", "risk"],
    }
    rows = [
        row("GV.OC-01", 2, H="Strength — Monitored [POL-A §8]."),
        row("GV.OC-02", 3, H="Strength — Monitored [INT-X]."),
    ]
    found = run_check(ctx(analysis(rows)), "prefix_constraint", params)
    assert [f.location.outcome_id for f in found] == ["GV.OC-01"]
    assert "an interview or risk citation" in found[0].message


def test_forbid_text_patterns_reports_once_per_cell() -> None:
    params = {
        "column": "H",
        "prefixes": ["Gap"],
        "all_prefixes": ALL,
        "forbid_text_patterns": [r"(?i)did not cover", r"(?i)no information"],
    }
    rows = [
        row("GV.OC-01", 2, H="Gap — Interviews did not cover it; no information."),
        row("GV.OC-02", 3, H="Gap — No policy and no practice evidence."),
    ]
    found = run_check(ctx(analysis(rows)), "prefix_constraint", params)
    assert [f.location.outcome_id for f in found] == ["GV.OC-01"]
