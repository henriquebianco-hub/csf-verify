"""Boundary tests for the magic numbers: word limits, summarize threshold, row sets, max_listed."""

from __future__ import annotations

from csf_verify.config import OrgConfig, RecordCheck
from csf_verify.core import level_of
from csf_verify.profiles import load_profile
from tests.helpers import analysis, ctx, full_rows, records, row, run_check


def _params(profile_id: str, suffix: str) -> dict:
    profile = load_profile(profile_id)
    return next(dict(rule.params) for rule in profile.rules if rule.id.endswith(suffix))


def _words(n: int) -> str:
    return " ".join(["word"] * n)


def _count(text: str, column: str, params: dict) -> int:
    a = analysis([row("GV.OC-01", 2, **{column: text})])
    return len(run_check(ctx(a), "word_limit", params))


def test_g_word_limit_boundary() -> None:
    params = _params("sp1353-ipd.uc2", "g-word-limit")
    assert _count(_words(40), "G", params) == 0
    assert _count(_words(41), "G", params) == 1


def test_word_limit_finding_points_at_the_cell() -> None:
    params = _params("sp1353-ipd.uc2", "g-word-limit")
    text = _words(41)
    found = run_check(ctx(analysis([row("GV.OC-01", 2, G=text)])), "word_limit", params)
    assert len(found) == 1
    assert found[0].location.column == "G"
    assert found[0].evidence == text


def test_h_word_limit_boundary() -> None:
    params = _params("sp1353-ipd.uc2", "h-word-limit")
    assert _count("Strength — " + _words(40), "H", params) == 0
    assert _count("Strength — " + _words(41), "H", params) == 1


def test_h_word_limit_ignores_the_citation() -> None:
    params = _params("sp1353-ipd.uc2", "h-word-limit")
    assert _count("Strength — " + _words(40) + " [POL-A §1]", "H", params) == 0
    assert _count("Strength — " + _words(41) + " [POL-A §1]", "H", params) == 1


def test_n_word_limit_boundary() -> None:
    params = _params("sp1353-ipd.uc3", "n-word-limit")
    assert _count("Addressed — " + _words(55), "N", params) == 0
    assert _count("Addressed — " + _words(56), "N", params) == 1


def test_o_word_limit_boundary() -> None:
    params = _params("sp1353-ipd.uc3", "o-word-limit")
    assert _count(_words(40), "O", params) == 0
    assert _count(_words(41), "O", params) == 1


def _blank_rows(n: int):
    return [row(f"GV.OC-{i:02d}", i + 2, G="Policy [POL-A §1].") for i in range(1, n + 1)]


def test_summarize_above_is_exactly_ten() -> None:
    params = {"columns": ["G"], "level": "subcategory", "summarize_above": 10}
    ten = run_check(ctx(analysis(_blank_rows(10))), "cell_blank", params)
    assert len(ten) == 10
    eleven = run_check(ctx(analysis(_blank_rows(11))), "cell_blank", params)
    assert len(eleven) == 1
    assert eleven[0].location.row is None
    assert "cannot tell existing content" in eleven[0].message


def _subcategories():
    return [r for r in full_rows() if level_of(r.outcome_id) == "subcategory"]


def test_row_set_at_106_105_and_107() -> None:
    params = {"level": "subcategory", "order": True}
    rows = _subcategories()
    assert len(rows) == 106
    assert run_check(ctx(analysis(rows)), "row_set", params) == []

    missing = run_check(ctx(analysis(rows[:-1])), "row_set", params)
    assert len(missing) == 1 and "is missing" in missing[0].message

    duplicate = run_check(ctx(analysis([*rows, rows[0]])), "row_set", params)
    assert len(duplicate) == 1 and "appears 2 times" in duplicate[0].message


def test_record_message_lists_five_and_says_more() -> None:
    check = RecordCheck(
        id="supported",
        description="all devices run supported firmware",
        record_set="inventory",
        columns=["H"],
        claim_pattern="all devices",
        field="support_end",
        op="date_on_or_after",
        value="2026-01-01",
        record_id_field="id",
    )
    rows = [{"id": f"DEV-{i}", "support_end": "2020-01-01"} for i in range(6)]
    a = analysis([row("PR.PS-02", 2, H="All devices run supported firmware.")])
    found = run_check(
        ctx(
            a,
            org=OrgConfig(record_checks=[check]),
            records={"inventory": records("inventory", rows)},
        ),
        "record_consistency",
        {"max_listed": 5},
    )
    assert len(found) == 1
    assert "and 1 more" in found[0].message
