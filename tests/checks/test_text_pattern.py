from tests.helpers import analysis, ctx, row, run_check

STATE = {
    "column": "N",
    "level": "all",
    "require": [{"pattern": r"(?i)\b(?:partially |not )?addressed\s*(?:[—:]|$)", "label": "state"}],
}


def test_required_pattern_passes_and_fails() -> None:
    rows = [row("GV.OC-01", 2, N="Addressed — Keep it."), row("GV.OC-02", 3, N="Keep it.")]
    found = run_check(ctx(analysis(rows)), "text_pattern", STATE)
    assert [f.location.outcome_id for f in found] == ["GV.OC-02"]
    assert found[0].message == "Column N for GV.OC-02 does not state."


def test_blank_cells_are_skipped_unless_asked() -> None:
    rows = [row("GV.OC-01", 2, C="no"), row("GV.OC-02", 3, C="yes")]
    params = {
        "column": "D",
        "level": "all",
        "when_column": "C",
        "when_pattern": r"(?i)^\s*no\b",
        "require": [{"pattern": r"\S", "label": "give a rationale"}],
        "reason": "C says no.",
    }
    assert run_check(ctx(analysis(rows)), "text_pattern", params) == []
    found = run_check(ctx(analysis(rows)), "text_pattern", {**params, "skip_blank": False})
    assert [f.location.cell for f in found] == ["D2"]
    assert found[0].message.endswith("does not give a rationale. C says no.")


def test_forbidden_pattern_quotes_the_show_group() -> None:
    params = {
        "column": "N",
        "level": "all",
        "forbid": [
            {"pattern": r"(?i)^(?:addressed — )?(?P<show>the|a)\b", "label": "starts badly"}
        ],
    }
    rows = [row("GV.OC-01", 2, N="Addressed — The thing."), row("GV.OC-02", 3, N="Do it.")]
    found = run_check(ctx(analysis(rows)), "text_pattern", params)
    assert [f.message for f in found] == ["Column N for GV.OC-01 starts badly ('The')."]
