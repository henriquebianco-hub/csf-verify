from tests.helpers import analysis, ctx, full_rows, row, run_check


def test_valid_core_passes() -> None:
    assert run_check(ctx(analysis(full_rows())), "core_id_valid") == []


def test_outdated_and_malformed_ids_fail() -> None:
    found = run_check(ctx(analysis([row("DE.CM-04"), row("not an id", 3)])), "core_id_valid")
    assert [f.location.cell for f in found] == ["A2", "A3"]
    assert "not in the CSF 2.0 Core" in found[0].message
    assert "not a CSF outcome identifier" in found[1].message
