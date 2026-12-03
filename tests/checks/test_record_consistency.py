import datetime as dt

from csf_verify.config import OrgConfig, RecordCheck
from tests.helpers import analysis, ctx, records, row, run_check

CHECK = RecordCheck(
    id="supported",
    description="all fleet devices run vendor-supported firmware",
    record_set="inventory",
    columns=["H"],
    claim_pattern=r"\ball (fleet )?devices\b[^.]*\bsupported\b",
    field="support_end",
    op="date_on_or_after",
    value="{assessment_date}",
)
INVENTORY = records(
    "inventory",
    [
        {"id": "DEV-1", "support_end": "2026-06-30"},
        {"id": "DEV-2", "support_end": "2029-02-15"},
        {"id": "DEV-3", "support_end": "not known"},
    ],
)
CLAIM = row("PR.PS-02", 2, H="Strength — All fleet devices run vendor-supported firmware [INT-X].")


def test_agreeing_records_pass() -> None:
    org = OrgConfig(assessment_date=dt.date(2026, 11, 16), record_checks=[CHECK])
    inv = {"inventory": INVENTORY[1:2]}
    assert run_check(ctx(analysis([CLAIM]), org=org, records=inv), "record_consistency") == []


def test_conflicting_records_fail() -> None:
    org = OrgConfig(assessment_date=dt.date(2026, 11, 16), record_checks=[CHECK])
    found = run_check(
        ctx(analysis([CLAIM]), org=org, records={"inventory": INVENTORY}), "record_consistency"
    )
    assert len(found) == 1
    assert "2 of 3 inventory records disagree (DEV-1, DEV-3)" in found[0].message


def test_missing_assessment_date_is_reported() -> None:
    org = OrgConfig(record_checks=[CHECK])
    found = run_check(
        ctx(analysis([CLAIM]), org=org, records={"inventory": INVENTORY}), "record_consistency"
    )
    assert len(found) == 1 and "assessment_date" in found[0].message


def test_other_operators() -> None:
    check = CHECK.model_copy(
        update={"op": "in", "value": ["patched"], "field": "state", "claim_pattern": "all devices"}
    )
    org = OrgConfig(record_checks=[check])
    inv = {
        "inventory": records(
            "inventory", [{"id": "A", "state": "patched"}, {"id": "B", "state": "late"}]
        )
    }
    r = row("PR.PS-02", 2, H="Strength — all devices patched [INT-X].")
    found = run_check(ctx(analysis([r]), org=org, records=inv), "record_consistency")
    assert "(B)" in found[0].message
