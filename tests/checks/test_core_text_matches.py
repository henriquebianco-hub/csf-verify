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


def test_gv_oc_04_follows_cswp_29_and_still_accepts_the_template_wording() -> None:
    # The bundled Core takes GV.OC-04 from the CSF 2.0 itself (CSWP 29), not from NIST's
    # Organizational Profile Template v1.0, which drops "external". Analyses copied from the
    # template are not flagged.
    from csf_verify.core import load_core

    element = load_core().get("GV.OC-04")
    assert element is not None and "external stakeholders depend on" in element.text
    template = (
        "Critical objectives, capabilities, and services that stakeholders depend on or "
        "expect from the organization are understood and communicated"
    )
    rows = full_rows({"GV.OC-04": {"B": template}})
    assert run_check(ctx(analysis(rows)), "core_text_matches") == []
