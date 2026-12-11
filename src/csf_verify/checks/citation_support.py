"""AI-assisted: does the passage a citation points to support the claim that cites it?

Runs only with a model configured (``csf-verify check --ai``). For each citation in the given
columns it finds the cited passage in the source documents (``csf_verify.passages``) and asks
the model one question about that claim and that passage. A finding is raised when the
model's verdict is one of ``verdicts``. Findings are advisory (their profile's layer is
``ai-advisory``) and record the model, prompt version, passage sent and answer.
"""

from __future__ import annotations

from typing import Any

from pydantic import Field

from csf_verify.ai.judge import JudgeContext, JudgeLimitReached, Verdict
from csf_verify.checks.context import CheckContext, LevelParams, Missing
from csf_verify.models import Finding
from csf_verify.passages import find_passage

LABEL = {
    "does_not_support": "does not support",
    "partially_supports": "supports only part of",
    "unclear": "is unclear about",
    "supports": "supports",
}


class P(LevelParams):
    """``columns``: cells whose citations are checked. ``claim_columns``: cells holding the
    claim those citations back (default: the citing cell itself, for a layout with a separate
    references column). ``verdicts``: the model answers that raise a finding.
    ``document_kinds``: citation kinds whose ID names a document."""

    columns: list[str]
    claim_columns: list[str] = Field(default_factory=list)
    verdicts: list[Verdict]
    document_kinds: list[str] = Field(default_factory=list)


def needs(ctx: CheckContext, params: dict[str, Any]) -> list[Missing]:
    missing = []
    if ctx.judge is None:
        missing.append(Missing(input="--ai"))
    if ctx.sources is None:
        missing.append(Missing(input="--sources"))
    return missing


def check(ctx: CheckContext, params: dict[str, Any]) -> list[Finding]:
    p = P.model_validate(params)
    if ctx.judge is None or ctx.sources is None:
        return []
    register = [*(ctx.org_register or []), *(ctx.analysis.source_register or [])]
    out: list[Finding] = []
    for row in ctx.rows(p.level):
        for col in p.columns:
            cited = row.cell(col)
            claim_cols = p.claim_columns or [col]
            claim = "\n".join(row.cell(c) for c in claim_cols if row.cell(c).strip())
            if p.claim_columns:
                claim = f"{claim}\n(Cited: {cited})"
            seen: set[str] = set()
            for c in ctx.citations_in(cited, col, row.row):
                if c.raw in seen:
                    continue
                seen.add(c.raw)
                passage = find_passage(c, ctx.sources, register, tuple(p.document_kinds))
                if passage is None:
                    continue
                context = JudgeContext(
                    outcome_id=row.outcome_id,
                    where=ctx.where(claim_cols[0]),
                    citation=c.raw,
                    document=passage.document,
                )
                try:
                    judgment = ctx.judge.support(claim, passage.text, context)
                except JudgeLimitReached:
                    return out
                if judgment.verdict not in p.verdicts:
                    continue
                message = (
                    f"AI-assisted: the passage {c.raw} points to ({passage.document}) "
                    f"{LABEL[judgment.verdict]} what {_lower_first(ctx.where(claim_cols[0]))} for "
                    f"{row.outcome_id} says. {judgment.rationale}"
                ).strip()
                evidence = (
                    f"Model {judgment.model}, prompt {judgment.prompt_version}, verdict "
                    f"{judgment.verdict}.\nPassage sent ({c.raw}, {passage.document}):\n"
                    f"{passage.text}"
                )
                out.append(
                    ctx.finding(ctx.at(row, col), message, evidence=evidence, discriminator=c.raw)
                )
    return out


def _lower_first(where: str) -> str:
    """ "Column G" -> "column G", "The evidence" -> "the evidence" (keeps the column letter)."""
    return where[:1].lower() + where[1:]
