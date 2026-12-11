"""Rewrite examples/device-lifecycle/expected/ and uc3/expected/ from `csf-verify demo`.

Run only after a deliberate change to rules, messages or report layout, and explain the change in
the commit message. Never run it just to make a failing test pass.

Usage: uv run python scripts/update_golden.py
"""

from __future__ import annotations

import os
from pathlib import Path

from csf_verify.cli import FORMATS, demo_inputs, write_reports
from csf_verify.engine import run

ROOT = Path(__file__).resolve().parent.parent


def main() -> None:
    os.environ.pop("SOURCE_DATE_EPOCH", None)
    for use_case, folder in (
        ("uc2", "examples/device-lifecycle/expected"),
        ("uc3", "examples/device-lifecycle/uc3/expected"),
    ):
        inputs = demo_inputs(use_case=use_case)
        result = run(inputs)
        for path in write_reports(result.report, ROOT / folder, list(FORMATS), inputs.analysis):
            print(f"wrote {path.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
