from csf_verify.models import RegisterEntry, Source
from tests.helpers import analysis, ctx, run_check

ORG = [
    RegisterEntry(id="POL-ISP", title="Information Security Policy v3.2", path="isp.md", row=2),
    RegisterEntry(id="RR", title="Risk register", path="risk.csv", row=3),
]


def test_matching_entries_pass() -> None:
    a = analysis([], register=["POL-ISP"])
    a = a.model_copy(
        update={
            "source_register": [
                RegisterEntry(id="POL-ISP", title="Info sec policy", row=2),
                RegisterEntry(id="RR-04", title="Risk register entry R-04: scanning", row=3),
            ]
        }
    )
    sources = [Source(id="isp.md", path="isp.md"), Source(id="risk.csv", path="risk.csv")]
    assert run_check(ctx(a, org_register=ORG, sources=sources), "register_matches_sources") == []


def test_unknown_entry_and_missing_file_fail() -> None:
    a = analysis([]).model_copy(
        update={
            "source_register": [
                RegisterEntry(id="POL-BCP", title="Business Continuity Plan v2.0", row=7),
            ]
        }
    )
    found = run_check(
        ctx(a, org_register=ORG, sources=[Source(id="isp.md", path="isp.md")]),
        "register_matches_sources",
    )
    assert len(found) == 2
    assert "POL-BCP" in found[0].message and found[0].location.row == 7
    assert "risk.csv" in found[1].message


def test_without_org_register_nothing_runs() -> None:
    assert run_check(ctx(analysis([])), "register_matches_sources") == []
