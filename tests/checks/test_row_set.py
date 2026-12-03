from csf_verify.models import Row
from tests.helpers import analysis, ctx, full_rows, row, run_check


def _subs(rows: list[Row]) -> list[Row]:
    return rows


def test_complete_set_passes() -> None:
    assert run_check(ctx(analysis(full_rows())), "row_set", {"level": "subcategory"}) == []


def test_missing_added_duplicate_and_order() -> None:
    rows = full_rows()
    ids = [r.outcome_id for r in rows]
    i = ids.index("RS.MA-02")
    rows[i], rows[i + 1] = rows[i + 1], rows[i]  # out of order
    rows = [r for r in rows if r.outcome_id != "DE.CM-06"]  # missing
    rows.append(row("PR.IP-12", 500))  # added
    rows.append(rows[10].model_copy(update={"row": 501}))  # duplicate
    found = run_check(ctx(analysis(rows)), "row_set", {"level": "subcategory", "order": True})
    messages = sorted(f.message for f in found)
    assert any("DE.CM-06 is missing" in m for m in messages)
    assert any("PR.IP-12 is not one of the 106" in m for m in messages)
    assert any("appears 2 times" in m for m in messages)
    assert any("RS.MA-02 is out of Core order" in m for m in messages)
    assert len(found) == 4


def test_order_can_be_ignored() -> None:
    rows = full_rows()
    rows[2], rows[3] = rows[3], rows[2]
    assert run_check(ctx(analysis(rows)), "row_set", {"level": "subcategory", "order": False}) == []
