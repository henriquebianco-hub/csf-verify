from csf_verify.models import RegisterEntry
from tests.helpers import analysis, ctx, records, row, run_check

PARAMS = {
    "column": "H",
    "open_statuses": ["Open", "In Progress"],
    "forbidden_prefixes": ["Strength"],
    "all_prefixes": ["Strength", "Partial", "Gap", "Undetermined"],
}
RISKS = records(
    "risk-register",
    [
        {"id": "R-04", "status": "Open"},
        {"id": "R-07", "status": "Closed"},
        {"id": "RR-09", "status": "in progress"},
    ],
)


def _analysis(*rows):  # type: ignore[no-untyped-def]
    a = analysis(list(rows))
    return a.model_copy(
        update={
            "source_register": [
                RegisterEntry(id="RR-04", title="Risk register entry R-04: scanning gaps"),
                RegisterEntry(id="RR-07", title="Risk register entry R-07: log retention"),
            ]
        }
    )


def test_closed_risk_or_partial_rating_passes() -> None:
    a = _analysis(
        row("ID.RA-01", 2, H="Strength — Retention extended [RR-07]."),
        row("ID.RA-02", 3, H="Partial — Scanning incomplete [RR-04]."),
    )
    assert run_check(ctx(a, risk_register=RISKS), "risk_entry_as_evidence", PARAMS) == []


def test_open_risk_cited_for_strength_fails() -> None:
    a = _analysis(
        row("ID.RA-01", 2, H="Strength — Scanning covers all devices [RR-04; INT-X]."),
        row("ID.RA-02", 3, H="Strength — Done [RR-09]."),
    )
    found = run_check(ctx(a, risk_register=RISKS), "risk_entry_as_evidence", PARAMS)
    assert [f.location.outcome_id for f in found] == ["ID.RA-01", "ID.RA-02"]
    assert "status 'Open'" in found[0].message


def test_without_risk_register_nothing_runs() -> None:
    a = _analysis(row("ID.RA-01", 2, H="Strength — Scanning [RR-04]."))
    assert run_check(ctx(a), "risk_entry_as_evidence", PARAMS) == []


def test_exempt_outcomes_are_skipped() -> None:
    # ID.RA-03 is "threats are identified and recorded": the register entry is the evidence.
    a = _analysis(
        row("ID.RA-03", 2, H="Strength — The register records the threat [RR-04]."),
        row("ID.RA-01", 3, H="Strength — Scanning covers all devices [RR-04]."),
    )
    params = {**PARAMS, "exempt_outcomes": ["ID.RA-03"]}
    found = run_check(ctx(a, risk_register=RISKS), "risk_entry_as_evidence", params)
    assert [f.location.outcome_id for f in found] == ["ID.RA-01"]
