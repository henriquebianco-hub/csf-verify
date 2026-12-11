"""citation_support: the AI-assisted check, with a fake judge (never a live model)."""

from __future__ import annotations

from dataclasses import dataclass, field

from csf_verify.ai.judge import JudgeContext, JudgeLimitReached, Judgment
from csf_verify.checks.context import Missing
from csf_verify.checks.registry import missing_inputs
from csf_verify.loaders import InputFile
from csf_verify.loaders.sources import load_sources
from csf_verify.models import RegisterEntry
from tests.helpers import analysis, ctx, row, run_check

SOURCES = load_sources(
    [
        InputFile(
            "policy.md",
            b"# Policy\n\n## 3. Risk\n\n3.1 Objectives yearly.\n\n"
            b"3.2 Appetite: four hours.\n\n## 4. Roles\n",
        ),
        InputFile("interviews.md", b"# Notes\n\n## INT-X - CISO\n\n- Reviews are informal.\n"),
    ]
)
REGISTER = [RegisterEntry(id="POL-A", title="Policy", path="policy.md")]
PARAMS = {"columns": ["G", "H"], "verdicts": ["does_not_support"], "level": "all"}


@dataclass
class FakeJudge:
    verdict: str = "does_not_support"
    model: str = "fake-model"
    calls: list[tuple[str, str, JudgeContext]] = field(default_factory=list)
    limit: int | None = None

    def support(self, claim: str, passage: str, context: JudgeContext) -> Judgment:
        if self.limit is not None and len(self.calls) >= self.limit:
            raise JudgeLimitReached
        self.calls.append((claim, passage, context))
        return Judgment(self.verdict, "Says six hours.", self.model, "support-v1")  # type: ignore[arg-type]


def _run(judge: FakeJudge | None, g: str = "Appetite is six hours [POL-A §3.2].", **kw: object):
    a = analysis([row("GV.RM-03", 10, G=g, H="Strength — informal [INT-X].")])
    c = ctx(a, sources=SOURCES, org_register=REGISTER, judge=judge)
    return run_check(c, "citation_support", {**PARAMS, **kw})


def test_model_sees_only_the_claim_and_the_cited_passage() -> None:
    judge = FakeJudge(verdict="supports")
    assert _run(judge) == []
    claim, passage, context = judge.calls[0]
    assert claim == "Appetite is six hours [POL-A §3.2]."
    assert passage == "3.2 Appetite: four hours."
    assert context.citation == "POL-A §3.2" and context.document == "policy.md"
    assert context.where == "Column G" and context.outcome_id == "GV.RM-03"
    # the interview citation resolves through the heading that names it
    assert judge.calls[1][1].startswith("## INT-X - CISO")


def test_a_matching_verdict_is_an_auditable_finding() -> None:
    findings = _run(FakeJudge())
    assert len(findings) == 2
    f = findings[0]
    assert f.location.column == "G" and f.location.row == 10
    assert f.message.startswith(
        "AI-assisted: the passage POL-A §3.2 points to (policy.md) does "
        "not support what column G for GV.RM-03 says."
    )
    assert "Says six hours." in f.message
    assert "Model fake-model, prompt support-v1, verdict does_not_support." in f.evidence
    assert "3.2 Appetite: four hours." in f.evidence


def test_other_verdicts_raise_nothing() -> None:
    for verdict in ("supports", "partially_supports", "unclear"):
        assert _run(FakeJudge(verdict=verdict)) == []
    assert len(_run(FakeJudge(verdict="partially_supports"), verdicts=["partially_supports"])) == 2


def test_citations_without_a_passage_are_not_sent() -> None:
    judge = FakeJudge()
    _run(judge, g="Made up [POL-A §9.9]. Whole document [POL-A].")
    assert [c[2].citation for c in judge.calls] == ["INT-X"]


def test_a_repeated_citation_in_one_cell_is_asked_once() -> None:
    judge = FakeJudge()
    _run(judge, g="One [POL-A §3.2]. Two [POL-A §3.2].")
    assert [c[2].citation for c in judge.calls] == ["POL-A §3.2", "INT-X"]


def test_separate_claim_column() -> None:
    judge = FakeJudge(verdict="supports")
    a = analysis([row("GV.RM-03", 10, N="Target: four hours.", Q="POL-A §3.2")])
    c = ctx(a, sources=SOURCES, org_register=REGISTER, judge=judge)
    run_check(c, "citation_support", {**PARAMS, "columns": ["Q"], "claim_columns": ["N"]})
    claim, _, context = judge.calls[0]
    assert claim == "Target: four hours.\n(Cited: POL-A §3.2)"
    assert context.where == "Column N"


def test_limit_stops_asking_and_keeps_earlier_findings() -> None:
    assert len(_run(FakeJudge(limit=1))) == 1


def test_needs_a_model_and_sources() -> None:
    a = analysis([row("GV.RM-03", 10, G="x")])
    assert _run(None) == []
    assert missing_inputs("citation_support", ctx(a), PARAMS) == [
        Missing(input="--ai"),
        Missing(input="--sources"),
    ]
    assert (
        missing_inputs("citation_support", ctx(a, sources=SOURCES, judge=FakeJudge()), PARAMS) == []
    )
