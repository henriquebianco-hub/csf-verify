"""`csf-verify ai eval`: how often a model agrees with labeled cases.

The cases (``examples/device-lifecycle/ai-eval/cases.yaml``) are claims about the fictional
example sources, each with the verdict a careful reviewer would give. The passage for each
case is looked up in the source file the same way the check does, so the model sees exactly
what it would see in a real run.
"""

from __future__ import annotations

import time
from collections import Counter
from collections.abc import Callable
from dataclasses import dataclass
from pathlib import Path

import yaml
from pydantic import BaseModel, ConfigDict

from csf_verify.ai.judge import VERDICTS, Judge, JudgeContext, Verdict
from csf_verify.models import Source
from csf_verify.passages import lines_with_id, section_text


class Case(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    id: str
    claim: str
    citation: str
    document: str
    locator: str = ""
    find: str = ""
    expected: Verdict


@dataclass(frozen=True)
class CaseResult:
    case: Case
    verdict: Verdict
    rationale: str
    seconds: float


@dataclass(frozen=True)
class EvalResult:
    model: str
    results: list[CaseResult]

    @property
    def agreement(self) -> float:
        return sum(r.verdict == r.case.expected for r in self.results) / max(len(self.results), 1)

    def caught(self, verdict: str) -> tuple[int, int]:
        """(cases with this expected verdict that the model gave, cases with it expected)."""
        wanted = [r for r in self.results if r.case.expected == verdict]
        return sum(r.verdict == verdict for r in wanted), len(wanted)

    @property
    def false_alarms(self) -> tuple[int, int]:
        """Supported claims the model flagged (does not support, or supports only part)."""
        ok = [r for r in self.results if r.case.expected == "supports"]
        flagged = ("does_not_support", "partially_supports")
        return sum(r.verdict in flagged for r in ok), len(ok)

    @property
    def confusion(self) -> Counter[tuple[str, str]]:
        return Counter((r.case.expected, r.verdict) for r in self.results)

    @property
    def median_seconds(self) -> float:
        times = sorted(r.seconds for r in self.results)
        return times[len(times) // 2] if times else 0.0


def default_cases_path() -> Path:
    from csf_verify.examples import example_dir

    return example_dir() / "ai-eval" / "cases.yaml"


def load_cases(path: Path) -> list[Case]:
    raw = yaml.safe_load(path.read_text("utf-8"))
    return [Case.model_validate(item) for item in raw["cases"]]


def passage_for(case: Case, sources_dir: Path) -> str:
    path = sources_dir / case.document
    text = path.read_text("utf-8")
    found = (
        section_text(text, case.locator)
        if case.locator
        else lines_with_id(Source(id=case.document, path=case.document, text=text), case.find)
    )
    if not found:
        raise ValueError(f"case {case.id}: nothing found in {case.document}")
    return found


def run_eval(
    judge: Judge,
    cases: list[Case],
    sources_dir: Path,
    progress: Callable[[int, int, CaseResult], None] | None = None,
) -> EvalResult:
    results: list[CaseResult] = []
    for i, case in enumerate(cases, 1):
        passage = passage_for(case, sources_dir)
        context = JudgeContext(
            outcome_id=case.id, where="The claim", citation=case.citation, document=case.document
        )
        start = time.monotonic()
        judgment = judge.support(case.claim, passage, context)
        result = CaseResult(case, judgment.verdict, judgment.rationale, time.monotonic() - start)
        results.append(result)
        if progress:
            progress(i, len(cases), result)
    return EvalResult(model=judge.model, results=results)


SHORT = {
    "supports": "supports",
    "partially_supports": "part",
    "does_not_support": "not",
    "unclear": "unclear",
}


def summary_lines(result: EvalResult) -> list[str]:
    caught_n, total_n = result.caught("does_not_support")
    caught_p, total_p = result.caught("partially_supports")
    fa, ok = result.false_alarms
    lines = [
        f"Model {result.model}: agrees with {result.agreement:.0%} of {len(result.results)} cases.",
        f"  Unsupported claims caught: {caught_n} of {total_n}",
        f"  Overstated claims caught (supports only part): {caught_p} of {total_p}",
        f"  False alarms on supported claims: {fa} of {ok}",
        f"  Median time per question: {result.median_seconds:.1f} s",
        "",
        "  Expected (rows) against the model's answer (columns):",
        "  " + " " * 20 + "".join(SHORT[v].rjust(10) for v in VERDICTS),
    ]
    for expected in VERDICTS[:3]:
        row = "".join(str(result.confusion[(expected, v)]).rjust(10) for v in VERDICTS)
        lines.append(f"  {SHORT[expected].ljust(20)}{row}")
    return lines
