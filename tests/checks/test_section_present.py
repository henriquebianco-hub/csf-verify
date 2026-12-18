from tests.helpers import analysis, ctx, run_check


def test_present_section_passes() -> None:
    a = analysis([], sections={"register": True})
    assert (
        run_check(
            ctx(a),
            "section_present",
            {"section": "register", "label": "register", "min_entries": 1},
        )
        == []
    )


def test_missing_section_fails() -> None:
    a = analysis([], register=None, sections={"register": False})
    found = run_check(
        ctx(a), "section_present", {"section": "register", "label": "source register"}
    )
    assert len(found) == 1 and "no source register" in found[0].message


def test_empty_section_fails() -> None:
    a = analysis([], register=[], sections={"register": True})
    found = run_check(
        ctx(a), "section_present", {"section": "register", "label": "register", "min_entries": 1}
    )
    assert len(found) == 1 and "0 recognizable entries" in found[0].message


def test_section_not_in_layout_is_skipped() -> None:
    assert (
        run_check(ctx(analysis([])), "section_present", {"section": "verification", "label": "v"})
        == []
    )


def test_empty_sheet_fails() -> None:
    """An empty "Verification" sheet used to count as part 4 being there."""
    a = analysis([], sections={"verification": True})
    a = a.model_copy(
        update={
            "sections": {"verification": a.sections["verification"].model_copy(update={"text": ""})}
        }
    )
    found = run_check(
        ctx(a), "section_present", {"section": "verification", "label": "verification"}
    )
    assert len(found) == 1 and "('Verification') sheet is empty" in found[0].message
