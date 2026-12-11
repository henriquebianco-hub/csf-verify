from tests.helpers import analysis, ctx, row, run_check


def test_declared_kinds_pass_and_missing_kinds_fail() -> None:
    c = ctx(analysis([row("GV.OC-01")]))
    assert run_check(c, "citation_kinds_declared", {"kinds": ["policy", "risk"]}) == []
    found = run_check(c, "citation_kinds_declared", {"kinds": ["policy", "requirement", "x"]})
    assert len(found) == 1 and "requirement, x" in found[0].message
