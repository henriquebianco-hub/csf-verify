"""Which model answers the AI-assisted checks: from command-line options, then environment.

- provider: ``--ai-provider`` or CSFV_AI_PROVIDER: ollama (default), openai-compatible or
  anthropic.
- model: ``--ai-model`` or CSFV_AI_MODEL; required except for anthropic.
- endpoint: ``--ai-endpoint`` or CSFV_AI_ENDPOINT; defaults to the provider's.
- API key: CSFV_AI_API_KEY, else ANTHROPIC_API_KEY (anthropic) or OPENAI_API_KEY.
- options: CSFV_AI_OPTIONS, a JSON object added to each request. For ollama the default is
  ``{"reasoning_effort": "none"}`` (no "thinking"); ``{"reasoning_effort": "low"}`` brings it back.

An API key is only ever read from the environment, never from an option or a file, and is
never written to a report, the cache or the terminal.
"""

from __future__ import annotations

import json
import os
import re
from collections.abc import Mapping
from dataclasses import dataclass, field
from typing import Any

from csf_verify.ai.adapters.anthropic import DEFAULT_MODEL as ANTHROPIC_MODEL
from csf_verify.ai.adapters.anthropic import ENDPOINT as ANTHROPIC_ENDPOINT
from csf_verify.ai.adapters.anthropic import AnthropicJudge
from csf_verify.ai.adapters.openai_compat import OLLAMA, OpenAICompatJudge
from csf_verify.ai.judge import Judge

PROVIDERS = ("ollama", "openai-compatible", "anthropic")
OLLAMA_DEFAULTS: dict[str, Any] = {"reasoning_effort": "none"}
LOCAL_HOSTS = {"localhost", "127.0.0.1", "::1", "[::1]"}


class AIConfigError(ValueError):
    pass


@dataclass(frozen=True)
class AISettings:
    provider: str
    model: str
    endpoint: str
    api_key: str = field(default="", repr=False)
    options: dict[str, Any] = field(default_factory=dict)

    @property
    def host(self) -> str:
        m = re.match(r"^[a-zA-Z][a-zA-Z0-9+.-]*://(?:[^@/]*@)?(\[[^\]]+\]|[^/:?#]+)", self.endpoint)
        return m.group(1).lower() if m else self.endpoint

    @property
    def is_local(self) -> bool:
        return self.host in LOCAL_HOSTS


def settings_from(
    provider: str | None = None,
    model: str | None = None,
    endpoint: str | None = None,
    env: Mapping[str, str] | None = None,
) -> AISettings:
    env = os.environ if env is None else env
    provider = (provider or env.get("CSFV_AI_PROVIDER") or "ollama").strip().lower()
    if provider not in PROVIDERS:
        raise AIConfigError(f"unknown AI provider {provider!r}; use {', '.join(PROVIDERS)}")
    model = (model or env.get("CSFV_AI_MODEL") or "").strip()
    endpoint = (endpoint or env.get("CSFV_AI_ENDPOINT") or "").strip()
    if provider == "anthropic":
        model = model or ANTHROPIC_MODEL
        endpoint = endpoint or ANTHROPIC_ENDPOINT
        key = env.get("CSFV_AI_API_KEY") or env.get("ANTHROPIC_API_KEY") or ""
        if not key:
            raise AIConfigError(
                "the anthropic provider needs your API key in ANTHROPIC_API_KEY (or "
                "CSFV_AI_API_KEY)"
            )
    else:
        endpoint = endpoint or OLLAMA
        key = env.get("CSFV_AI_API_KEY") or env.get("OPENAI_API_KEY") or ""
        if not model:
            raise AIConfigError(
                "choose a model with --ai-model or CSFV_AI_MODEL (for Ollama, for example "
                "qwen3.5:4b; see `ollama list`)"
            )
    raw_options = env.get("CSFV_AI_OPTIONS", "").strip()
    try:
        options = json.loads(raw_options) if raw_options else {}
    except json.JSONDecodeError as exc:
        raise AIConfigError(f"CSFV_AI_OPTIONS is not valid JSON: {exc.msg}") from None
    if not isinstance(options, dict):
        raise AIConfigError("CSFV_AI_OPTIONS must be a JSON object")
    if provider == "ollama":
        # Small local models answer this question as well without "thinking", and many times
        # faster on a CPU (measured: about 40 s a question with it, and no answer within the
        # token limit). CSFV_AI_OPTIONS can turn it back on.
        options = {**OLLAMA_DEFAULTS, **options}
    return AISettings(provider, model, endpoint, key, options)


def make_judge(settings: AISettings) -> Judge:
    if settings.provider == "anthropic":
        return AnthropicJudge(
            api_key=settings.api_key, model=settings.model, endpoint=settings.endpoint
        )
    return OpenAICompatJudge(
        model=settings.model,
        endpoint=settings.endpoint,
        api_key=settings.api_key,
        extra=settings.options,
    )


def destination(settings: AISettings) -> str:
    """One line for the terminal saying where claims and passages are sent."""
    if settings.is_local:
        return (
            f"AI-assisted checks: model {settings.model} on this computer ({settings.endpoint}). "
            "Nothing leaves your computer."
        )
    return (
        f"AI-assisted checks: model {settings.model} at {settings.host}. Each cited claim and "
        f"the passage it cites are sent to {settings.host}; nothing else is."
    )
