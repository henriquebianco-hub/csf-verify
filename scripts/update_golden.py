"""Rewrite the expected/ folders of examples/device-lifecycle/ (demo, uc1, uc3 and clean).

Run only after a deliberate change to rules, messages or report layout, and explain the change in
the commit message. Never run it just to make a failing test pass.

Usage: uv run python scripts/update_golden.py
"""

from __future__ import annotations

import os
from pathlib import Path

from csf_verify.cli import FORMATS, write_reports
from csf_verify.engine import run
from csf_verify.examples import clean_example_inputs, demo_inputs

ROOT = Path(__file__).resolve().parent.parent


def main() -> None:
    os.environ.pop("SOURCE_DATE_EPOCH", None)
    for inputs, folder in (
        (demo_inputs(use_case="uc2"), "examples/device-lifecycle/expected"),
        (demo_inputs(use_case="uc1"), "examples/device-lifecycle/uc1/expected"),
        (demo_inputs(use_case="uc3"), "examples/device-lifecycle/uc3/expected"),
        (clean_example_inputs("uc2"), "examples/device-lifecycle/clean/expected-uc2"),
        (clean_example_inputs("uc3"), "examples/device-lifecycle/clean/expected-uc3"),
        (clean_example_inputs("uc1"), "examples/device-lifecycle/clean/expected-uc1"),
    ):
        result = run(inputs)
        for path in write_reports(result.report, ROOT / folder, list(FORMATS), inputs.analysis):
            print(f"wrote {path.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
