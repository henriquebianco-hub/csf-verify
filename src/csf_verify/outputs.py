"""Render a findings report into its output files, as bytes (no file system needed)."""

from __future__ import annotations

from csf_verify.core import load_core
from csf_verify.loaders import InputFile
from csf_verify.models import FindingsReport
from csf_verify.report.html import render_html
from csf_verify.report.json import to_json
from csf_verify.report.markdown import render_markdown
from csf_verify.report.sarif import to_sarif
from csf_verify.report.xlsx_annotate import annotate, annotated_name

FORMATS = ("html", "md", "json", "sarif", "xlsx")


def render_outputs(
    report: FindingsReport, formats: list[str], analysis: InputFile | None = None
) -> list[tuple[str, bytes]]:
    """(file name, bytes) for each selected output. Every format comes from the same report;
    the annotated workbook (xlsx) also needs the analysis workbook and is skipped without it."""
    core = load_core()
    out: list[tuple[str, bytes]] = []
    if "xlsx" in formats and analysis is not None and analysis.suffix in (".xlsx", ".xlsm"):
        out.append((annotated_name(analysis.name), annotate(report, analysis)))
    for fmt, name in (
        ("json", "findings.json"),
        ("sarif", "findings.sarif"),
        ("md", "report.md"),
        ("html", "report.html"),
    ):
        if fmt not in formats:
            continue
        if fmt == "json":
            text = to_json(report)
        elif fmt == "sarif":
            text = to_sarif(report)
        elif fmt == "md":
            text = render_markdown(report, core)
        else:
            text = render_html(report, core)
        out.append((name, text.encode("utf-8")))
    return out
