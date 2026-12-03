from tests.helpers import analysis, ctx, full_rows, run_check

DASHED = (
    "Legal, regulatory, and contractual requirements regarding cybersecurity — "
    "including privacy and civil liberties obligations — are understood and managed."
)
CSF_11 = "Physical devices and systems within the organization are inventoried"


def test_official_text_passes() -> None:
    assert run_check(ctx(analysis(full_rows())), "core_text_matches") == []


def test_small_typography_differences_pass() -> None:
    rows = full_rows({"GV.OC-03": {"B": DASHED}})
    assert run_check(ctx(analysis(rows)), "core_text_matches") == []


def test_csf_11_text_fails() -> None:
    rows = full_rows({"ID.AM-01": {"B": CSF_11}})
    found = run_check(ctx(analysis(rows)), "core_text_matches", {"column": "B", "threshold": 90})
    assert len(found) == 1 and found[0].location.outcome_id == "ID.AM-01"
