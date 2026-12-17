"""Corner cases in real inputs found by probing every loader (Dec 17, 2026): headers, typography,
encodings and damaged files that once dropped rows, misread IDs, raised false alarms or stopped
with an internal error."""

from __future__ import annotations

import dataclasses
import io
import random
import zipfile
from collections import Counter
from collections.abc import Callable

import openpyxl
import pytest
import yaml

from csf_verify.checks.context import split_prefix
from csf_verify.core import load_core, parse_outcome_id
from csf_verify.engine import RunInputs, run
from csf_verify.examples import clean_example_inputs, demo_inputs
from csf_verify.loaders import InputFile
from csf_verify.loaders.document import CATEGORY
from csf_verify.loaders.register import load_register
from csf_verify.loaders.sources import SourceError, extract_text
from csf_verify.loaders.tabular import TableError, read_grids
from csf_verify.report.markdown import render_markdown

SHEET = "Current and Target Profile"


def _edited(inputs: RunInputs, edit: Callable[[openpyxl.Workbook], None]) -> RunInputs:
    wb = openpyxl.load_workbook(io.BytesIO(inputs.analysis.data))
    edit(wb)
    buf = io.BytesIO()
    wb.save(buf)
    return dataclasses.replace(inputs, analysis=InputFile("edited.xlsx", buf.getvalue()))


def _as_csv(inputs: RunInputs, header_a: str) -> RunInputs:
    wb = openpyxl.load_workbook(io.BytesIO(inputs.analysis.data))
    lines = []
    for n, values in enumerate(wb[SHEET].iter_rows(values_only=True)):
        cells = ["" if v is None else str(v) for v in values]
        if n == 0:
            cells[0] = header_a
        lines.append(",".join('"' + c.replace('"', '""') + '"' for c in cells))
    data = ("\n".join(lines) + "\n").encode("utf-8")
    return dataclasses.replace(inputs, analysis=InputFile("analysis.csv", data))


def _rules(inputs: RunInputs) -> Counter[str]:
    return Counter(f.rule_id for f in run(inputs).report.findings)


# --- the profile table ------------------------------------------------------------------------


@pytest.mark.parametrize("header", ["ID", "IT", "Outcome ID"])
def test_a_two_letter_column_header_is_a_name_not_a_column_letter(header: str) -> None:
    """A column headed "ID" used to be read as a column named ID, so no row had an outcome ID
    and every one of the 106 Subcategories was reported missing."""

    def rename(wb: openpyxl.Workbook) -> None:
        wb[SHEET]["A1"] = header

    xlsx = _edited(clean_example_inputs("uc2"), rename)
    assert run(xlsx).report.run.analysis.rows_checked == 134
    assert _rules(xlsx) == Counter()
    csv = _as_csv(clean_example_inputs("uc2"), header)
    assert run(csv).report.run.analysis.rows_checked == 134


@pytest.mark.parametrize(
    ("written", "read"),
    [
        ("GV.OC\u201301", "GV.OC-01"),  # en dash (Word's AutoFormat)
        ("GV.OC\u201101", "GV.OC-01"),  # non-breaking hyphen
        ("GV.OC\u221201", "GV.OC-01"),  # minus sign
        ("GV.OC\u201001", "GV.OC-01"),  # Unicode hyphen
        ("\u200bGV.OC-01", "GV.OC-01"),  # zero-width space
        ("\ufeffGV.OC-01", "GV.OC-01"),  # byte order mark left at the start of a cell
        ("GV.OC-01\u00a0", "GV.OC-01"),
        ("ID.AM\u20131", "ID.AM-1"),  # still a CSF 1.1 ID, reported as outdated
        ("GV.OC \u2014 Organizational Context", "GV.OC"),
        ("GV.OC\u2014Organizational Context", "GV.OC"),
    ],
)
def test_typographic_dashes_and_invisible_characters_in_ids(written: str, read: str) -> None:
    """ "GV.OC–01" used to be read as the Category GV.OC."""
    assert parse_outcome_id(written) == read


def test_an_en_dash_in_every_id_gives_a_clean_report() -> None:
    def dashes(wb: openpyxl.Workbook) -> None:
        for (cell,) in wb[SHEET].iter_rows(min_col=1, max_col=1, min_row=2):
            if isinstance(cell.value, str):
                cell.value = cell.value.replace("-", "\u2013", 1)

    assert _rules(_edited(clean_example_inputs("uc2"), dashes)) == Counter()


def test_a_subcategory_with_an_en_dash_is_not_a_category_heading() -> None:
    assert CATEGORY.search("See GV.OC\u201301 for the mission") is None
    assert CATEGORY.search("GV.OC \u2013 Organizational Context").group(1) == "GV.OC"  # type: ignore[union-attr]


@pytest.mark.parametrize("space", ["\u00a0", "\u2009", "\u202f", "\t"])
def test_a_prefix_followed_by_any_space_is_read(space: str) -> None:
    """ "Partial\u00a0— ..." (a non-breaking space before the dash, common in Word and in AI
    output) used to be an invalid prefix."""
    prefixes = ["Strength", "Partial", "Gap", "Undetermined", "Not applicable"]
    assert split_prefix(f"Partial{space}— Policy exists [POL-01].", prefixes) == (
        "Partial",
        "Policy exists [POL-01].",
    )


def test_a_non_breaking_space_after_the_prefix_is_not_a_finding() -> None:
    def nbsp(wb: openpyxl.Workbook) -> None:
        for (cell,) in wb[SHEET].iter_rows(min_col=8, max_col=8, min_row=2):
            if isinstance(cell.value, str) and " \u2014 " in cell.value:
                cell.value = cell.value.replace(" \u2014 ", "\u00a0\u2014 ", 1)

    assert _rules(_edited(clean_example_inputs("uc2"), nbsp)) == Counter()


# --- CSV encodings and delimiters ---------------------------------------------------------------

REGISTER = "id,title,path,type\nPOL-01,Information Security Policy,policy.md,policy\n"


@pytest.mark.parametrize(
    ("name", "data"),
    [
        ("register.csv", REGISTER.encode("utf-8")),
        ("register.csv", REGISTER.encode("utf-8-sig")),
        ("register.csv", REGISTER.replace(",", ";").encode("cp1252")),  # Excel, pt-BR/de/fr
        ("register.txt", REGISTER.replace(",", "\t").encode("utf-16")),  # Excel "Unicode Text"
        ("register.tsv", REGISTER.replace(",", "\t").encode("utf-8")),
    ],
)
def test_register_csv_in_the_encodings_and_delimiters_excel_writes(name: str, data: bytes) -> None:
    entries = load_register(InputFile(name, data))
    assert [(e.id, e.title, e.path) for e in entries] == [
        ("POL-01", "Information Security Policy", "policy.md")
    ]


def test_commas_inside_quoted_cells_do_not_make_a_semicolon_file_a_comma_file() -> None:
    data = b'id;title;path\nPOL-01;"Policy, v2";policy.md\n'
    assert read_grids(InputFile("r.csv", data))["r"][1] == ["POL-01", "Policy, v2", "policy.md"]


def test_a_comma_file_with_a_semicolon_in_a_cell_stays_a_comma_file() -> None:
    data = b'id,title,path\nPOL-01,"Policy; v2",policy.md\n'
    assert read_grids(InputFile("r.csv", data))["r"][1] == ["POL-01", "Policy; v2", "policy.md"]


def test_undecodable_csv_names_the_file() -> None:
    with pytest.raises(TableError, match=r"r\.csv: .*UTF-8"):
        read_grids(InputFile("r.csv", b"id,title\nPOL-01,\x81\x8d\x90\n"))


def test_a_cell_longer_than_the_csv_module_default_is_read() -> None:
    long = "x" * 300_000
    grid = read_grids(InputFile("r.csv", f"a,b\n{long},1\n".encode()))["r"]
    assert grid[1] == [long, "1"]


@pytest.mark.parametrize("data", [b"", b"\n\n", b",,,\n,,\n"])
def test_an_empty_source_register_is_an_input_error(data: bytes) -> None:
    """An empty --register used to be accepted, so every citation read as unregistered."""
    with pytest.raises(TableError, match="register is empty"):
        load_register(InputFile("register.csv", data))


def test_a_damaged_workbook_names_the_file() -> None:
    with pytest.raises(TableError, match=r"broken\.xlsx: not a readable Excel workbook"):
        read_grids(InputFile("broken.xlsx", b"not a zip"))


# --- the risk register ----------------------------------------------------------------------


def _risk_register_with_cover(csv: InputFile) -> InputFile:
    wb = openpyxl.Workbook()
    cover = wb.active
    assert cover is not None
    cover.title = "Cover"
    cover.append(["Document control"])
    cover.append(["Version", "Status", "Owner"])  # one header word, not a register
    cover.append(["1.0", "Approved", "CISO"])
    ws = wb.create_sheet("Register")
    for line in read_grids(csv)[csv.stem]:
        ws.append(line)
    buf = io.BytesIO()
    wb.save(buf)
    return InputFile("risk-register.xlsx", buf.getvalue())


def test_a_risk_register_after_a_cover_sheet_is_found() -> None:
    """The register used to be read from the first sheet only, so a cover sheet silenced the
    open-risk checks."""
    inputs = demo_inputs()
    assert inputs.risk_register is not None
    expected = _rules(inputs)["sp1353-ipd.uc2.open-risk-not-control"]
    assert expected >= 1
    moved = dataclasses.replace(
        inputs, risk_register=_risk_register_with_cover(inputs.risk_register)
    )
    assert _rules(moved)["sp1353-ipd.uc2.open-risk-not-control"] == expected


# --- source documents -------------------------------------------------------------------------


def _zip(entries: dict[str, str]) -> bytes:
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w") as z:
        for k, v in entries.items():
            z.writestr(k, v)
    return buf.getvalue()


@pytest.mark.parametrize("suffix", [".docx", ".pdf", ".xlsx"])
@pytest.mark.parametrize(
    "data", [b"", b"\x00" * 64, b"%PDF-1.4\ngarbage", _zip({"a.txt": "hi"})], ids=str
)
def test_a_damaged_source_is_an_input_error_naming_the_file(suffix: str, data: bytes) -> None:
    """A damaged .docx or .pdf source used to stop the run with an internal error."""
    with pytest.raises(SourceError, match=rf"policy\{suffix}: not a readable"):
        extract_text(InputFile(f"policy{suffix}", data))


def test_an_unreadable_source_is_named_in_the_report() -> None:
    """A .doc source, or one with no text, used to be read as empty without a word, so every
    citation to it looked made up."""
    inputs = demo_inputs()
    assert inputs.sources is not None
    blank_pdf = _blank_pdf()
    extra = [InputFile("old-policy.doc", b"\xd0\xcf\x11\xe0"), InputFile("scan.pdf", blank_pdf)]
    report = run(dataclasses.replace(inputs, sources=[*inputs.sources, *extra])).report
    notices = " ".join(report.run.notices)
    assert "old-policy.doc was not read" in notices
    assert "No text was found in source scan.pdf" in notices
    assert "old-policy.doc was not read" in render_markdown(report, load_core())
    assert not any("source" in n.lower() for n in run(inputs).report.run.notices)


def _blank_pdf() -> bytes:
    from pypdf import PdfWriter

    writer = PdfWriter()
    writer.add_blank_page(width=200, height=200)
    buf = io.BytesIO()
    writer.write(buf)
    return buf.getvalue()


# --- no input may stop the run with an internal error -------------------------------------------

PAYLOADS = {
    "empty": b"",
    "nul": b"\x00" * 200,
    "random": bytes(random.Random(7).randrange(256) for _ in range(3000)),
    "zip-not-office": _zip({"a.txt": "hi"}),
    "utf16-text": "a,b\n1,2\n".encode("utf-16"),
    "unterminated-quote": b'a,b\n"open,1\n',
    "yaml-list": b"- 1\n- 2\n",
}
ROLES = {
    "analysis": [".xlsx", ".csv"],
    "register": [".csv", ".xlsx"],
    "risk_register": [".csv", ".xlsx"],
    "records": [".csv", ".xlsx"],
    "sources": [".docx", ".pdf", ".xlsx", ".md"],
    "org_config": [".yaml"],
    "ai_register": [".csv"],
    "assumptions": [".xlsx"],
}


@pytest.mark.parametrize(
    ("role", "suffix"), [(r, s) for r, sufs in ROLES.items() for s in sufs], ids=str
)
def test_malformed_files_in_every_role_are_input_errors(role: str, suffix: str) -> None:
    base = clean_example_inputs("uc2")
    for label, data in PAYLOADS.items():
        f = InputFile(f"bad{suffix}", data)
        value: object = [f] if role in ("records", "sources") else f
        try:
            run(dataclasses.replace(base, **{role: value}))
        except (ValueError, yaml.YAMLError):
            pass  # the CLI and the page turn these into one clear line
        except Exception as exc:  # pragma: no cover - the failure message is the point
            pytest.fail(f"{role}{suffix} {label}: internal error {type(exc).__name__}: {exc}")
