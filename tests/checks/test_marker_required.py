from tests.helpers import analysis, ctx, row, run_check

PARAMS = {
    "column": "H",
    "marker": "(documented process; not observed)",
    "citation_kinds_only": ["policy"],
    "skip_prefixes": ["Gap", "Undetermined"],
}


def test_marker_or_practitioner_source_passes() -> None:
    rows = [
        row(
            "GV.OC-01", 2, H="Partial — MFA required [POL-A §5] (documented process; not observed)."
        ),
        row("GV.OC-02", 3, H="Partial — MFA in use [POL-A §5; INT-X]."),
        row("GV.OC-03", 4, H="Gap — No policy [POL-A]."),
    ]
    assert run_check(ctx(analysis(rows)), "marker_required", PARAMS) == []


def test_policy_only_without_marker_fails() -> None:
    rows = [row("GV.OC-01", 2, H="Partial — MFA required [POL-A §5].")]
    assert len(run_check(ctx(analysis(rows)), "marker_required", PARAMS)) == 1
