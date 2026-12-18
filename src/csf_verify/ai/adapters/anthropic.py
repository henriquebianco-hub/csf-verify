"""Anthropic's Messages API, with the user's own API key.

Raw HTTPS rather than the Anthropic SDK, so that no provider SDK is a dependency
(map/_shared/rules.md, "No provider lock-in"). The answer is constrained to the verdict schema
with structured outputs.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any

from csf_verify.ai.adapters._http import post_json
from csf_verify.ai.judge import (
    PROMPT_VERSION,
    VERDICTS,
    JudgeContext,
    Judgment,
    build_messages,
    parse_answer,
)

ENDPOINT = "https://api.anthropic.com/v1"
DEFAULT_MODEL = "claude-haiku-5-5"
API_VERSION = "2026-10-21"
SCHEMA = {
    "type": "object",
    "properties": {
        "verdict": {"type": "string", "enum": list(VERDICTS)},
        "rationale": {"type": "string"},
    },
    "required": ["verdict", "rationale"],
    "additionalProperties": False,
}


@dataclass
class AnthropicJudge:
    api_key: str
    model: str = DEFAULT_MODEL
    endpoint: str = ENDPOINT
    timeout: float = 120.0

    def support(self, claim: str, passage: str, context: JudgeContext) -> Judgment:
        m = build_messages(claim, passage, context)
        body: dict[str, Any] = {
            "model": self.model,
            "max_tokens": 4000,  # room for the model's own thinking before the short answer
            "output_config": {"effort": "low", "format": {"type": "json_schema", "schema": SCHEMA}},
            "system": m.system,
            "messages": [{"role": "user", "content": m.user}],
        }
        headers = {"x-api-key": self.api_key, "anthropic-version": API_VERSION}
        data = post_json(
            self.endpoint.rstrip("/") + "/messages",
            body,
            headers,
            self.timeout,
            what="the Anthropic API",
        )
        if data.get("stop_reason") == "refusal":
            return Judgment("unclear", "The model declined to answer.", self.model, PROMPT_VERSION)
        text = "".join(
            str(block.get("text", ""))
            for block in data.get("content", [])
            if isinstance(block, dict) and block.get("type") == "text"
        )
        verdict, rationale = parse_answer(text)
        return Judgment(verdict, rationale, self.model, PROMPT_VERSION)
