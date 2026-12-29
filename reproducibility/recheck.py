"""Check every saved AI answer again and compare with the recorded findings. No AI is used.

    uv run python reproducibility/recheck.py                 # this checkout, 3 times each
    uv run --no-project --with csf-verify==1.1.0 python reproducibility/recheck.py
                                                             # a release from PyPI
    uv run python reproducibility/recheck.py --write         # record this version's findings

For each answer it runs the Use Case 2 checks several times, with the source files in a different
order each time, and compares a SHA256 of the findings with results/findings-by-version.json.
Exit code 0: everything matches. 1: something differs. 2: nothing recorded for this version.
"""

from __future__ import annotations

import argparse
import collections
import hashlib
import json
import platform
import sys
from pathlib import Path

import csf_verify
from csf_verify.engine import RunInputs, run
from csf_verify.loaders import InputFile
from csf_verify.report.json import to_json

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
HALVERSTON = ROOT / "examples" / "nist-sp1353-halverston"
CLAUDE = ROOT / "tests" / "fixtures" / "real-model-output"
RECORD = HERE / "results" / "findings-by-version.json"


def answers() -> dict[str, Path]:
    """Every saved answer: the first cloud runs (kept with the tests), then runs/<setting>/<run>."""
    out = {f"{p.stem.removesuffix('-uc2')}/run-1": p for p in sorted(CLAUDE.glob("claude-*.xlsx"))}
    for p in sorted((HERE / "runs").glob("*/run-*/analysis-uc2.xlsx")):
        out[f"{p.parent.parent.name}/{p.parent.name}"] = p
    return out


def findings(path: Path, shift: int = 0) -> list[dict]:
    """The findings on one answer, with the source files rotated by ``shift``."""
    docs = sorted(HALVERSTON.glob("Halverston_*.docx"))
    shift %= len(docs)
    inputs = RunInputs(
        analysis=InputFile.from_path(path),
        use_case="uc2",
        sources=[InputFile.from_path(p) for p in docs[shift:] + docs[:shift]],
        risk_register=InputFile.from_path(HALVERSTON / "Halverston_Risk_Register_v1.0.xlsx"),
    )
    result: list[dict] = json.loads(to_json(run(inputs).report))["findings"]
    return result


def summary(found: list[dict]) -> dict:
    text = json.dumps(found, sort_keys=True, ensure_ascii=False)
    rules = collections.Counter(f["rule_id"] for f in found)
    return {
        "findings": len(found),
        "sha256": hashlib.sha256(text.encode("utf-8")).hexdigest(),
        "by_rule": dict(sorted(rules.items())),
    }


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--repeat", type=int, default=3, help="checks per answer (default 3)")
    ap.add_argument("--write", action="store_true", help="record the findings of this version")
    a = ap.parse_args()

    version = csf_verify.__version__
    record = json.loads(RECORD.read_text("utf-8")) if RECORD.exists() else {}
    expected = record.get(version, {})
    print(f"csf-verify {version}, Python {platform.python_version()}, {platform.system()}")

    now: dict[str, dict] = {}
    unstable, different = [], []
    for name, path in answers().items():
        seen = [summary(findings(path, i)) for i in range(a.repeat)]
        now[name] = seen[0]
        same = all(s == seen[0] for s in seen)
        matches = expected.get(name) == seen[0]
        if not same:
            unstable.append(name)
        if name in expected and not matches:
            different.append(name)
        state = (
            "matches the record"
            if matches
            else ("DIFFERS from the record" if name in expected else "not recorded")
        )
        print(
            f"  {name:32} {seen[0]['findings']:4} findings  "
            f"{'same' if same else 'NOT THE SAME'} {a.repeat} times  {state}"
        )

    if a.write and not unstable:
        record[version] = now
        RECORD.write_text(json.dumps(record, indent=1, sort_keys=True) + "\n", "utf-8")
        print(f"Recorded {len(now)} answers for {version} in {RECORD.name}")
        return 0
    if unstable or different:
        print(f"FAILED: unstable {unstable}, different from the record {different}")
        return 1
    if set(now) - set(expected):
        print("Some answers have no record for this version; --write records them.")
        return 2
    print("All answers give the recorded findings.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
