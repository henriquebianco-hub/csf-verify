from tests.helpers import analysis, ctx, full_rows, run_check


def test_empty_target_columns_pass() -> None:
    assert (
        run_check(ctx(analysis(full_rows())), "cell_blank", {"columns": ["L", "M"], "level": "all"})
        == []
    )


def test_filled_target_column_fails() -> None:
    rows = full_rows({"GV": {"M": "3"}, "ID.RA-01": {"L": "High"}})
    found = run_check(ctx(analysis(rows)), "cell_blank", {"columns": ["L", "M"], "level": "all"})
    assert sorted(f.location.outcome_id or "" for f in found) == ["GV", "ID.RA-01"]
