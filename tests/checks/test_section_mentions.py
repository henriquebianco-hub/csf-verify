from csf_verify.models import Section
from tests.helpers import analysis, ctx, row, run_check

PARAMS = {
    "section": "assumptions",
    "label": "notes sheet",
    "items": [
        {"pattern": r"\(a\)", "label": "have section (a)"},
        {"pattern": r"(?i)\(b\)|costs", "label": "have section (b)"},
    ],
}


def _with_text(text: str, present: bool = True):  # type: ignore[no-untyped-def]
    a = analysis([row("GV.OC-01")])
    sec = Section(name="assumptions", sheet="Notes", present=present, text=text)
    return a.model_copy(update={"sections": {"assumptions": sec}})


def test_all_items_found() -> None:
    assert run_check(ctx(_with_text("(a) x\nCosts | y")), "section_mentions", PARAMS) == []


def test_missing_item_reported_once() -> None:
    found = run_check(ctx(_with_text("(a) only")), "section_mentions", PARAMS)
    assert [f.message for f in found] == ["The notes sheet does not have section (b)."]
    assert found[0].location.sheet == "Notes"


def test_missing_section_is_left_to_section_present() -> None:
    assert run_check(ctx(_with_text("", present=False)), "section_mentions", PARAMS) == []
    assert run_check(ctx(analysis([row("GV.OC-01")])), "section_mentions", PARAMS) == []
