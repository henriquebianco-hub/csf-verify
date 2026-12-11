"""Any OpenAI-compatible chat completions endpoint: Ollama, LM Studio, vLLM, llama.cpp's server,
or a hosted provider that offers one."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any

from csf_verify.ai.adapters._http import post_json
from csf_verify.ai.judge import PROMPT_VERSION, JudgeContext, Judgment, build_messages, parse_answer

OLLAMA = "http://localhost:11434/v1"


@dataclass
class OpenAICompatJudge:
    model: str
    endpoint: str = OLLAMA
    api_key: str = ""
    timeout: float = 300.0
    extra: dict[str, Any] = field(default_factory=dict)  # added to the request body

    def support(self, claim: str, passage: str, context: JudgeContext) -> Judgment:
        m = build_messages(claim, passage, context)
        body: dict[str, Any] = {
            "model": self.model,
            "messages": [
                {"role": "system", "content": m.system},
                {"role": "user", "content": m.user},
            ],
            "temperature": 0,
            "max_tokens": 400,
            "response_format": {"type": "json_object"},
            **self.extra,
        }
        headers = {"Authorization": f"Bearer {self.api_key}"} if self.api_key else {}
        data = post_json(
            self.endpoint.rstrip("/") + "/chat/completions",
            body,
            headers,
            self.timeout,
            what="the OpenAI-compatible endpoint",
        )
        try:
            text = str(data["choices"][0]["message"]["content"] or "")
        except (KeyError, IndexError, TypeError):
            text = ""
        verdict, rationale = parse_answer(text)
        return Judgment(verdict, rationale, self.model, PROMPT_VERSION)
