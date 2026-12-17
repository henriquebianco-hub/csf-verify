import pytest

from csf_verify.checks.core_text_matches import word_changes
from csf_verify.profiles import load_profile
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


# --- csf-2.0.core.text-verbatim: one changed word ------------------------------------------
# Wordings found in real CSF 2.0 catalogs published online (Dec 2026 sweep of 34 public files).

VERBATIM = load_profile("csf-2.0")


def _verbatim_params() -> dict:  # type: ignore[type-arg]
    rule = next(r for r in VERBATIM.rules if r.id == "csf-2.0.core.text-verbatim")
    return dict(rule.params)


@pytest.mark.parametrize(
    ("outcome", "text", "change"),
    [
        (
            "GV.SC-07",
            "The risks posed by a supplier, their products and services, and other third "
            "parties are identified, recorded, prioritized, assessed, responded to, and "
            "monitored over the course of the relationship",
            "'identified' for 'understood'",
        ),
        (
            "ID.RA-08",
            "Processes for receiving, tracking, and responding to vulnerability disclosures "
            "are established",
            "'tracking' for 'analyzing'",
        ),
        (
            "RC.RP-04",
            "Critical mission Sections and cybersecurity risk management are considered to "
            "establish post-incident operational norms",
            "'sections' for 'functions'",
        ),
    ],
)
def test_one_changed_word_is_reported_with_the_words(outcome: str, text: str, change: str) -> None:
    rows = full_rows({outcome: {"B": text}})
    c = ctx(analysis(rows))
    # Above the 90% screen, so the warning rule stays silent ...
    assert run_check(c, "core_text_matches", {"column": "B", "threshold": 90}) == []
    # ... and the verbatim rule names the change.
    found = run_check(c, "core_text_matches", _verbatim_params())
    assert [f.location.outcome_id for f in found] == [outcome]
    assert change in found[0].message


def test_verbatim_accepts_the_template_wording_and_typography() -> None:
    template = (
        "Critical objectives, capabilities, and services that stakeholders depend on or "
        "expect from the organization are understood and communicated"
    )
    rows = full_rows({"GV.OC-04": {"B": template}, "GV.OC-03": {"B": DASHED}})
    assert run_check(ctx(analysis(rows)), "core_text_matches", _verbatim_params()) == []


def test_verbatim_leaves_large_differences_to_the_warning_rule() -> None:
    rows = full_rows({"ID.AM-01": {"B": CSF_11}})
    assert run_check(ctx(analysis(rows)), "core_text_matches", _verbatim_params()) == []


def test_word_changes_lists_at_most_three() -> None:
    official = "one two three four five six seven eight"
    given = "uno two tres four cinco six siete eight"
    assert word_changes(given, official) == (
        "'uno' for 'one'; 'tres' for 'three'; 'cinco' for 'five'; and 1 more"
    )
    assert word_changes("a b c", "a b") == "'c' added"
    assert word_changes("a b", "a b c") == "'c' missing"
