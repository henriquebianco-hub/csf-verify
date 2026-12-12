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


def test_many_filled_rows_give_one_sheet_level_finding() -> None:
    """A workbook that already holds the other half of the template is summarized, not
    flagged cell by cell (audit F1)."""
    rows = full_rows({oid: {"L": "High", "N": "Addressed — x"} for oid in ["GV", "ID.RA-01", "PR"]})
    params = {"columns": ["L", "M", "N"], "level": "all", "summarize_above": 2}
    found = run_check(ctx(analysis(rows)), "cell_blank", params)
    assert len(found) == 1
    assert found[0].location.outcome_id is None
    assert "3 rows (6 cells)" in found[0].message
    assert found[0].evidence == "GV, ID.RA-01, PR"


def test_few_filled_rows_stay_per_cell() -> None:
    rows = full_rows({"GV": {"M": "3"}, "ID.RA-01": {"L": "High"}})
    params = {"columns": ["L", "M"], "level": "all", "summarize_above": 2}
    found = run_check(ctx(analysis(rows)), "cell_blank", params)
    assert sorted(f.location.outcome_id or "" for f in found) == ["GV", "ID.RA-01"]
