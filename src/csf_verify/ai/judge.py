"""The one question asked of a model, and the interface every provider implements."""

from __future__ import annotations

import hashlib
import json
import re
from dataclasses import dataclass
from importlib import resources
from typing import Literal, Protocol, get_args

Verdict = Literal["supports", "partially_supports", "does_not_support", "unclear"]
VERDICTS: tuple[str, ...] = get_args(Verdict)
PROMPT_VERSION = "support-v1"


@dataclass(frozen=True)
class JudgeContext:
    outcome_id: str
    where: str  # "Column G", "The evidence"
    citation: str  # the citation as written, for example "POL-ISP §2.1"
    document: str  # file name of the cited source


@dataclass(frozen=True)
class Judgment:
    verdict: Verdict
    rationale: str
    model: str
    prompt_version: str
    cached: bool = False


class Judge(Protocol):
    @property
    def model(self) -> str: ...

    def support(self, claim: str, passage: str, context: JudgeContext) -> Judgment: ...


class JudgeLimitReached(RuntimeError):
    """The run's limit on model calls (``--ai-limit``) was reached."""


class JudgeError(RuntimeError):
    """The provider could not be reached or refused the request. The message says what to do."""


@dataclass(frozen=True)
class Messages:
    system: str
    user: str


def _template() -> tuple[str, str]:
    text = resources.files("csf_verify.ai").joinpath(f"prompts/{PROMPT_VERSION}.txt")
    raw = text.read_text("utf-8")
    _, rest = raw.split("=== system ===\n", 1)
    system, user = rest.split("=== user ===\n", 1)
    return system.strip(), user.strip()


def build_messages(claim: str, passage: str, context: JudgeContext) -> Messages:
    system, user = _template()
    fields = {
        "where": context.where,
        "outcome_id": context.outcome_id,
        "claim": claim.strip(),
        "citation": context.citation,
        "document": context.document,
        "passage": passage.strip(),
    }
    # One pass over the template, so braces inside the claim or passage are left as they are.
    user = re.sub(r"\{(\w+)\}", lambda m: fields.get(m.group(1), m.group(0)), user)
    return Messages(system=system, user=user)


_JSON = re.compile(r"\{.*\}", re.S)


def parse_answer(text: str) -> tuple[Verdict, str]:
    """Verdict and rationale from a model's reply; anything unreadable is ``unclear``."""
    cleaned = re.sub(r"<think>.*?</think>", "", text, flags=re.S)
    match = _JSON.search(cleaned)
    if match:
        try:
            data = json.loads(match.group(0))
        except json.JSONDecodeError:
            data = None
        if isinstance(data, dict):
            verdict = str(data.get("verdict", "")).strip().lower().replace(" ", "_")
            rationale = " ".join(str(data.get("rationale", "")).split())
            if verdict in VERDICTS:
                return verdict, rationale[:600]  # type: ignore[return-value]
    return "unclear", "The model's answer could not be read: " + " ".join(cleaned.split())[:200]


def cache_key(model: str, claim: str, passage: str, context: JudgeContext) -> str:
    parts = [PROMPT_VERSION, model, claim, passage, context.citation, context.where]
    return hashlib.sha256("\x1f".join(parts).encode("utf-8")).hexdigest()
