from __future__ import annotations

import io

import openpyxl

from csf_verify.loaders import InputFile
from csf_verify.loaders.analysis import load_analysis
from csf_verify.loaders.records import load_records
from csf_verify.loaders.register import load_register
from csf_verify.loaders.sources import extract_text
from tests.conftest import EXAMPLE, HALVERSTON
from tests.helpers import CITATIONS, LAYOUT


def test_example_workbook_loads_all_parts() -> None:
    a = load_analysis(InputFile.from_path(EXAMPLE / "analysis-uc2.xlsx"), LAYOUT, CITATIONS)
    assert a.sheet == "Current and Target Profile"
    assert len(a.rows) == 136  # 134 template rows + one duplicate + one added row
    assert a.source_register is not None and "POL-ISP" in {e.id for e in a.source_register}
    assert a.assumptions is not None and len(a.assumptions) > 10
    assert all(s.present for s in a.sections.values())


def test_csv_with_letter_headers() -> None:
    data = "A,G,H\nGV.OC-01,Policy [POL-A §1].,Strength — ok [INT-X].\n".encode()
    a = load_analysis(InputFile("out.csv", data), LAYOUT, CITATIONS)
    assert a.rows[0].cell("G") == "Policy [POL-A §1]."
    assert a.rows[0].cell("H").startswith("Strength")
    assert a.sections["register"].present is False


def test_csv_with_template_headers_and_separate_register() -> None:
    header = '"CSF Outcome (Function, Category, or Subcategory)","Current Internal Practices"'
    data = f"{header}\nGV.OC-01: text,Partial — x [INT-X]\n".encode()
    reg = b"Citation ID,Source\nINT-X,Interview: CISO\nnot an id,ignored\n"
    a = load_analysis(
        InputFile("out.csv", data), LAYOUT, CITATIONS, register_file=InputFile("reg.csv", reg)
    )
    assert a.rows[0].outcome_id == "GV.OC-01"
    assert a.rows[0].cell("H").startswith("Partial")
    assert [e.id for e in a.source_register or []] == ["INT-X"]


def test_merged_cells_fill_their_range() -> None:
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = LAYOUT.sheet
    ws.append(["A", "B", "C", "D", "E", "F", "G", "H"])
    ws.append(["GV.OC-01", "", "", "", "", "", "Shared policy [POL-A].", "Strength — x [INT-X]."])
    ws.append(["GV.OC-02", "", "", "", "", "", "", "Partial — y [INT-X]."])
    ws.merge_cells("G2:G3")
    buf = io.BytesIO()
    wb.save(buf)
    a = load_analysis(InputFile("m.xlsx", buf.getvalue()), LAYOUT, CITATIONS)
    assert a.rows[1].cell("G") == "Shared policy [POL-A]."


def test_register_and_records() -> None:
    reg = load_register(InputFile.from_path(EXAMPLE / "register.csv"))
    assert reg[0].id == "POL-ISP" and reg[0].path.endswith(".md")
    inv = load_records(InputFile.from_path(EXAMPLE / "inventory.csv"))
    assert inv[0].set == "inventory" and inv[0].fields["support_end"]


def test_halverston_risk_register_header_is_found() -> None:
    risks = load_records(
        InputFile.from_path(HALVERSTON / "Halverston_Risk_Register_v1.0.xlsx"),
        ["Risk ID", "Status"],
    )
    assert risks and "Risk ID" in risks[0].fields and "Status" in risks[0].fields


def test_source_text_extraction() -> None:
    md = extract_text(InputFile.from_path(EXAMPLE / "sources" / "information-security-policy.md"))
    assert "multi-factor authentication" in md
    docx = extract_text(
        InputFile.from_path(
            HALVERSTON / "Halverston_Bank_Information_Security_Policy_Handbook_v1.0.docx"
        )
    )
    assert len(docx) > 1000


def test_csf_11_subcategory_is_not_read_as_its_category() -> None:
    from csf_verify.core import parse_outcome_id

    assert parse_outcome_id("ID.AM-1: Physical devices are inventoried") == "ID.AM-1"
    assert parse_outcome_id("PR.IP-12") == "PR.IP-12"
    assert parse_outcome_id("GV.OC-01") == "GV.OC-01"
    assert parse_outcome_id("GV.OC") == "GV.OC"


def test_id_from_another_catalog_is_not_read_as_a_csf_id() -> None:
    from csf_verify.core import parse_outcome_id

    # Privacy Framework outcomes start like CSF Categories; they must be kept whole.
    assert parse_outcome_id("ID.IM-P1") == "ID.IM-P1"
    assert parse_outcome_id("GV.RM-P2: Risk tolerance") == "GV.RM-P2"
    # Privacy Framework Functions and Categories too.
    assert parse_outcome_id("ID-P: Identify-P") == "ID-P"
    assert parse_outcome_id("ID.IM-P Inventory and Mapping") == "ID.IM-P"
    assert parse_outcome_id("ID-Protect") == "ID-Protect"
    assert parse_outcome_id("PR.AA-99") == "PR.AA-99"
    assert parse_outcome_id("PR.AA-1") == "PR.AA-1"
    assert parse_outcome_id("GV.OC-01 Organizational context") == "GV.OC-01"
    assert parse_outcome_id("GV.OC-01.") == "GV.OC-01"
    assert parse_outcome_id("GV.OC-01.The organizational mission") == "GV.OC-01"
    assert parse_outcome_id("GV.OC.Organizational Context") == "GV.OC"
    assert parse_outcome_id("GV.OC-01.1") == "GV.OC-01.1"
    assert parse_outcome_id("GV.OC-01x") == "GV.OC-01x"


def test_privacy_framework_row_is_left_to_the_privacy_framework_catalog() -> None:
    from tests.helpers import ctx, run_check

    data = (
        "A,G,H\n"
        "GV.OC-01,Policy [POL-A §1].,Strength — ok [INT-X].\n"
        "ID.IM-P1,Policy [POL-A §1].,Strength — ok [INT-X].\n"
        "ID.IM-P9,Policy [POL-A §1].,Strength — ok [INT-X].\n"
    ).encode()
    a = load_analysis(InputFile("out.csv", data), LAYOUT, CITATIONS)
    assert [r.outcome_id for r in a.rows] == ["GV.OC-01", "ID.IM-P1", "ID.IM-P9"]
    # Against the CSF Core alone, both are reported as not CSF identifiers.
    found = run_check(ctx(a), "core_id_valid")
    assert [f.location.outcome_id for f in found] == ["ID.IM-P1", "ID.IM-P9"]
    assert "not a CSF outcome identifier" in found[0].message
    # As the profiles run it: the CSF rule leaves them to the Privacy Framework rule, which
    # accepts ID.IM-P1 and reports ID.IM-P9.
    pf = "privacy-framework-1.0"
    assert run_check(ctx(a), "core_id_valid", {"leave_to": [pf]}) == []
    found = run_check(ctx(a), "core_id_valid", {"catalog": pf})
    assert [f.location.outcome_id for f in found] == ["ID.IM-P9"]
    assert "not in the Privacy Framework 1.0 Core" in found[0].message
