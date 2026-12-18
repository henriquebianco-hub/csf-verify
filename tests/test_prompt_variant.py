"""An analysis made with a variant of the published prompt (its workbook has a "Prompt variant"
sheet, as the split-by-Function runner writes) is labelled as such in every report, and the
checks do not change."""

from __future__ import annotations

import dataclasses
import io
import json

import openpyxl

from csf_verify.core import load_core
from csf_verify.engine import SPLIT_BY_FUNCTION, run
from csf_verify.examples import demo_inputs
from csf_verify.loaders import InputFile
from csf_verify.report.html import render_html
from csf_verify.report.json import to_json
from csf_verify.report.markdown import render_markdown
from csf_verify.report.sarif import to_sarif


def _with_variant_sheet(analysis: InputFile, rows: list[list[str]]) -> InputFile:
    wb = openpyxl.load_workbook(io.BytesIO(analysis.data))
    ws = wb.create_sheet("Prompt variant")
    for row in rows:
        ws.append(row)
    buf = io.BytesIO()
    wb.save(buf)
    return InputFile(analysis.name, buf.getvalue())


def _split_inputs(rows: list[list[str]] | None = None):  # type: ignore[no-untyped-def]
    inputs = demo_inputs()
    rows = rows if rows is not None else [["Key", "Value"], ["Variant", SPLIT_BY_FUNCTION]]
    return inputs, dataclasses.replace(inputs, analysis=_with_variant_sheet(inputs.analysis, rows))


def test_a_split_run_is_labelled_in_every_report() -> None:
    _, inputs = _split_inputs()
    report = run(inputs).report
    assert report.run.analysis_variant == SPLIT_BY_FUNCTION
    assert "split by CSF Function" in report.run.notices[0]
    assert "not the single prompt as published" in report.run.notices[0]
    assert "not NIST's method" in report.run.notices[0]
    core = load_core()
    assert "split by CSF Function" in render_markdown(report, core)
    assert "| Prompt variant | split-by-function" in render_markdown(report, core)
    html = render_html(report, core)
    assert "variant: split-by-function" in html and "split by CSF Function" in html
    assert json.loads(to_json(report))["run"]["analysis_variant"] == SPLIT_BY_FUNCTION
    props = json.loads(to_sarif(report))["runs"][0]["properties"]
    assert props["analysisVariant"] == SPLIT_BY_FUNCTION


def test_the_variant_sheet_changes_no_finding() -> None:
    plain, split = _split_inputs()
    a, b = run(plain).report, run(split).report
    assert [f.model_dump() for f in a.findings] == [f.model_dump() for f in b.findings]


def test_a_run_without_the_sheet_keeps_the_same_json() -> None:
    report = run(demo_inputs()).report
    assert report.run.analysis_variant is None
    assert "analysis_variant" not in json.loads(to_json(report))["run"]
    assert "analysisVariant" not in json.loads(to_sarif(report))["runs"][0]["properties"]


def test_an_unnamed_or_unknown_variant_is_still_labelled() -> None:
    _, inputs = _split_inputs([["Note", "made by hand"]])
    report = run(inputs).report
    assert report.run.analysis_variant == "unnamed"
    assert "not the prompt as published" in report.run.notices[0]
    _, inputs = _split_inputs([["Variant", "two-pass"]])
    assert '"two-pass"' in run(inputs).report.run.notices[0]
