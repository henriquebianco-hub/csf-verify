from tests.helpers import analysis, ctx, records, row, run_check

PARAMS = {
    "column": "Q",
    "level": "all",
    "citation_kind": "policy",
    "record_set": "requirements",
    "field": "priority",
    "values": ["Top"],
    "target_column": "L",
    "target_values": ["Top"],
    "reason": "Top stays top.",
}
REQS = records(
    "requirements", [{"id": "POL-A", "priority": "Top"}, {"id": "POL-B", "priority": "Low"}]
)


def test_top_requirement_needs_top_target() -> None:
    rows = [
        row("GV.OC-01", 2, Q="POL-A", L="top"),
        row("GV.OC-02", 3, Q="POL-A; POL-B", L="Medium"),
        row("GV.OC-03", 4, Q="POL-B", L="Low"),
        row("GV.OC-04", 5, Q="POL-Z", L="Low"),
    ]
    found = run_check(
        ctx(analysis(rows), records={"requirements": REQS}), "cited_record_value", PARAMS
    )
    assert [f.location.cell for f in found] == ["L3"]
    assert found[0].message == (
        "GV.OC-02 cites POL-A (priority Top), but column L is 'Medium'. Top stays top."
    )


def test_nothing_runs_without_records() -> None:
    rows = [row("GV.OC-01", 2, Q="POL-A")]
    assert run_check(ctx(analysis(rows)), "cited_record_value", PARAMS) == []
    found = run_check(
        ctx(analysis(rows), records={"requirements": REQS}), "cited_record_value", PARAMS
    )
    assert "column L is 'blank'" in found[0].message
