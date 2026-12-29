"""The saved AI answers in reproducibility/ give the recorded findings, on every platform CI runs.

No model is called. When a release changes a rule on purpose, record the new findings with
``uv run python reproducibility/recheck.py --write`` and explain the change in the changelog."""

from __future__ import annotations

import functools
import io
import json
import sys
from collections.abc import Callable
from pathlib import Path

import openpyxl
import pytest
from openpyxl.worksheet.worksheet import Worksheet

import csf_verify
from csf_verify.engine import RunInputs, run
from csf_verify.loaders import InputFile
from tests.conftest import HALVERSTON, ROOT
from tests.regressions.test_real_model_workbooks import PLANTED, SHEET

FOLDER = ROOT / "reproducibility"
sys.path.insert(0, str(FOLDER))
import recheck  # noqa: E402

ANSWERS = recheck.answers()
RECORD = json.loads(recheck.RECORD.read_text("utf-8"))
# Complete answers from local models (all 106 rows), beside the three Claude ones that
# test_real_model_workbooks.py already covers.
COMPLETE = ("qwen3.5-4b-think/run-1", "qwen4-35b-a3b-split/run-1", "qwen4-35b-a3b-split/run-2")


@pytest.mark.parametrize("name", ANSWERS)
def test_saved_answers_give_the_recorded_findings(name: str) -> None:
    record = RECORD.get(csf_verify.__version__) or list(RECORD.values())[-1]
    assert recheck.summary(recheck.findings(ANSWERS[name])) == record[name]


SOURCES = [InputFile.from_path(p) for p in sorted(HALVERSTON.glob("Halverston_*.docx"))]


@functools.cache
def _found(name: str, data: bytes) -> set[tuple[str, str]]:
    inputs = RunInputs(
        analysis=InputFile(Path(ANSWERS[name]).name, data),
        use_case="uc2",
        sources=SOURCES,
        risk_register=InputFile.from_path(HALVERSTON / "Halverston_Risk_Register_v1.0.xlsx"),
    )
    return {(f.rule_id, f.location.outcome_id or "") for f in run(inputs).report.findings}


@pytest.mark.parametrize("name", COMPLETE)
@pytest.mark.parametrize(("label", "edit", "rule", "outcome"), PLANTED, ids=[p[0] for p in PLANTED])
def test_a_mistake_planted_in_a_local_model_answer_is_caught(
    name: str, label: str, edit: Callable[[Worksheet], None], rule: str, outcome: str
) -> None:
    original = ANSWERS[name].read_bytes()
    if (rule, outcome) in _found(name, original):
        pytest.skip("the model made this mistake itself, so planting it shows nothing")
    wb = openpyxl.load_workbook(io.BytesIO(original))
    edit(wb[SHEET])
    buf = io.BytesIO()
    wb.save(buf)
    assert (rule, outcome) in _found(name, buf.getvalue()), label
