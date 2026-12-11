from tests.helpers import analysis, ctx, full_rows, row, run_check


def test_valid_core_passes() -> None:
    assert run_check(ctx(analysis(full_rows())), "core_id_valid") == []


def test_outdated_and_malformed_ids_fail() -> None:
    rows = [row("DE.CM-04"), row("not an id", 3), row("GV.ZZ-01", 4)]
    found = run_check(ctx(analysis(rows)), "core_id_valid")
    assert [f.location.cell for f in found] == ["A2", "A3", "A4"]
    assert "withdrew: incorporated into DE.CM-01, DE.CM-09" in found[0].message
    assert "not a CSF outcome identifier" in found[1].message
    assert "not in the CSF 2.0 Core" in found[2].message


def test_csf_11_numbering_names_the_csf_20_outcome() -> None:
    found = run_check(ctx(analysis([row("ID.AM-1")])), "core_id_valid")
    assert len(found) == 1
    assert found[0].location.outcome_id == "ID.AM-1"
    assert "CSF 1.1 numbering" in found[0].message and "ID.AM-01" in found[0].message


def test_withdrawn_subcategory_says_where_it_went() -> None:
    for oid in ("ID.AM-06", "ID.AM-6"):
        found = run_check(ctx(analysis([row(oid)])), "core_id_valid")
        assert "withdrew: incorporated into GV.RR-02, GV.SC-02" in found[0].message, oid


def test_withdrawn_category_says_where_it_went() -> None:
    found = run_check(ctx(analysis([row("PR.AC")])), "core_id_valid")
    assert "withdrew: moved to PR.AA" in found[0].message
