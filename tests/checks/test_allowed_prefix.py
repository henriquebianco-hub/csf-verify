from tests.helpers import analysis, ctx, row, run_check

PARAMS = {
    "column": "H",
    "values": ["Strength", "Partial", "Gap", "Undetermined"],
    "reason_required": ["Not applicable"],
}


def test_allowed_prefixes_pass() -> None:
    rows = [
        row("GV.OC-01", 2, H="Strength — ok [INT-X]"),
        row("GV.OC-02", 3, H="Partial - ok"),
        row("GV.OC-03", 4, H="Gap: none"),
        row("GV.OC-04", 5, H="Undetermined"),
        row("GV.OC-05", 6, H="Not applicable — out of scope"),
        row("GV.RM-01", 7, H=""),
    ]
    assert run_check(ctx(analysis(rows)), "allowed_prefix", PARAMS) == []


def test_unknown_prefix_and_missing_reason_fail() -> None:
    rows = [
        row("GV.OC-01", 2, H="Mostly in place — ok"),
        row("GV.OC-02", 3, H="Strengthened — prefix must be a whole word"),
        row("GV.OC-03", 4, H="Not applicable"),
    ]
    found = run_check(ctx(analysis(rows)), "allowed_prefix", PARAMS)
    assert [f.location.row for f in found] == [2, 3, 4]
    assert "gives no reason" in found[2].message


def test_bare_rating_word_is_reported_when_text_is_required() -> None:
    """The UC2 format is "<Prefix> — <1–2 sentences>": a bare "Gap" is not enough (audit F2)."""
    rows = [
        row("GV.OC-01", 2, H="Gap"),
        row("GV.OC-02", 3, H="Undetermined —"),
        row("GV.OC-03", 4, H="Gap — No practice evidence in the interviews."),
    ]
    params = {
        "column": "H",
        "values": ["Strength", "Partial", "Gap", "Undetermined"],
        "reason_required": ["Strength", "Partial", "Gap", "Undetermined", "Not applicable"],
    }
    found = run_check(ctx(analysis(rows)), "allowed_prefix", params)
    assert [f.location.outcome_id for f in found] == ["GV.OC-01", "GV.OC-02"]


def test_a_copied_column_label_is_named() -> None:
    """Qwen (one call per Function) copied the prompt's example and wrote "H: Partial — ..."."""
    from tests.helpers import analysis, ctx, row, run_check

    params = {"column": "H", "values": ["Strength", "Partial", "Gap"], "level": "subcategory"}
    c = ctx(
        analysis(
            [
                row("PR.AA-01", H="H: Partial — Staff confirm it [INT-X]."),
                row("PR.AA-02", 3, H="Good — x"),
            ]
        )
    )
    found = run_check(c, "allowed_prefix", params)
    assert "label 'H:' before 'Partial'" in found[0].message
    assert "label" not in found[1].message
