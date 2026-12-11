from tests.helpers import analysis, ctx, full_rows, run_check


def test_filled_cells_pass() -> None:
    assert run_check(ctx(analysis(full_rows())), "cell_not_blank", {"columns": ["G", "H"]}) == []


def test_blank_cell_fails() -> None:
    rows = full_rows({"RC.CO-04": {"G": ""}})
    found = run_check(ctx(analysis(rows)), "cell_not_blank", {"columns": ["G", "H"]})
    assert len(found) == 1
    assert found[0].location.column == "G" and "Current Policies" in found[0].message


def test_rollup_level_means_function_and_category_rows() -> None:
    from tests.helpers import analysis, ctx, row, run_check

    rows = [row("GV", 2), row("GV.OC", 3), row("GV.OC-01", 4)]
    found = run_check(ctx(analysis(rows)), "cell_not_blank", {"columns": ["M"], "level": "rollup"})
    assert [f.location.outcome_id for f in found] == ["GV", "GV.OC"]
