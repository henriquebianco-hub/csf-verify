"""Provider adapters against a stand-in server on 127.0.0.1, and settings from the environment."""

from __future__ import annotations

import pytest

from csf_verify.ai.adapters.anthropic import API_VERSION, AnthropicJudge
from csf_verify.ai.adapters.openai_compat import OpenAICompatJudge
from csf_verify.ai.config import AIConfigError, destination, make_judge, settings_from
from csf_verify.ai.judge import JudgeContext, JudgeError
from tests.ai.stub import stub_server

CTX = JudgeContext(outcome_id="GV.RM-03", where="Column G", citation="POL-A §3.2", document="p.md")


def test_openai_compatible_request_and_answer() -> None:
    with stub_server() as s:
        judge = OpenAICompatJudge(
            model="qwen3.5:4b", endpoint=s.url, extra={"reasoning_effort": "none"}
        )
        j = judge.support("Claim.", "3.2 Passage.", CTX)
    assert (j.verdict, j.rationale, j.model) == ("supports", "Stub answer.", "qwen3.5:4b")
    body, headers = s.requests[0], s.headers[0]
    assert body["model"] == "qwen3.5:4b" and body["temperature"] == 0
    assert (
        body["messages"][0]["role"] == "system" and "3.2 Passage." in body["messages"][1]["content"]
    )
    assert body["reasoning_effort"] == "none"
    assert "authorization" not in headers  # no key, no header


def test_openai_compatible_sends_a_key_only_as_a_header() -> None:
    with stub_server() as s:
        OpenAICompatJudge(model="m", endpoint=s.url, api_key="sk-test-123").support("c", "p", CTX)
    assert s.headers[0]["authorization"] == "Bearer sk-test-123"
    assert "sk-test-123" not in str(s.requests[0])


def test_anthropic_request_and_answer() -> None:
    with stub_server() as s:
        judge = AnthropicJudge(api_key="test-key", endpoint=s.url)
        j = judge.support("Claim.", "## 3. Section", CTX)
    assert j.verdict == "does_not_support" and j.model == "claude-haiku-5-5"
    body, headers = s.requests[0], s.headers[0]
    assert headers["x-api-key"] == "test-key" and headers["anthropic-version"] == API_VERSION
    assert "temperature" not in body and body["system"].startswith("You check citations")
    assert body["output_config"]["format"]["type"] == "json_schema"


def test_retries_then_succeeds() -> None:
    with stub_server() as s:
        s.status += [503]
        j = OpenAICompatJudge(model="m", endpoint=s.url).support("c", "p", CTX)
    assert j.verdict == "supports" and len(s.requests) == 2


@pytest.mark.parametrize(("status", "words"), [(401, "refused the API key"), (404, "model name")])
def test_errors_say_what_to_fix(status: int, words: str) -> None:
    with stub_server() as s:
        s.status += [status]
        with pytest.raises(JudgeError, match=words):
            OpenAICompatJudge(model="m", endpoint=s.url).support("c", "p", CTX)


def test_unreachable_endpoint(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr("time.sleep", lambda s: None)
    with pytest.raises(JudgeError, match="Could not reach"):
        OpenAICompatJudge(model="m", endpoint="http://127.0.0.1:9/v1", timeout=2).support(
            "c", "p", CTX
        )


def test_settings_defaults_to_local_ollama() -> None:
    s = settings_from(model="gemma4:e4b", env={})
    assert (s.provider, s.endpoint, s.is_local) == ("ollama", "http://localhost:11434/v1", True)
    assert s.options == {"reasoning_effort": "none"}  # thinking off: fast on a CPU
    think = settings_from(model="m", env={"CSFV_AI_OPTIONS": '{"reasoning_effort": "low"}'})
    assert think.options == {"reasoning_effort": "low"}
    other = settings_from(provider="openai-compatible", model="m", env={})
    assert other.options == {}
    assert "Nothing leaves your computer" in destination(s)
    assert isinstance(make_judge(s), OpenAICompatJudge)


def test_settings_from_environment() -> None:
    env = {
        "CSFV_AI_PROVIDER": "openai-compatible",
        "CSFV_AI_MODEL": "m",
        "CSFV_AI_ENDPOINT": "https://llm.example.org/v1",
        "OPENAI_API_KEY": "sk-secret",
        "CSFV_AI_OPTIONS": '{"reasoning_effort": "none"}',
    }
    s = settings_from(env=env)
    assert s.api_key == "sk-secret" and s.options == {"reasoning_effort": "none"}
    assert not s.is_local and s.host == "llm.example.org"
    line = destination(s)
    assert "sent to llm.example.org" in line and "sk-secret" not in line
    assert "sk-secret" not in repr(s)


def test_anthropic_needs_a_key_and_has_a_default_model() -> None:
    with pytest.raises(AIConfigError, match="ANTHROPIC_API_KEY"):
        settings_from(provider="anthropic", env={})
    s = settings_from(provider="anthropic", env={"ANTHROPIC_API_KEY": "k"})
    assert s.model == "claude-haiku-5-5" and s.host == "api.anthropic.com"
    assert isinstance(make_judge(s), AnthropicJudge)


@pytest.mark.parametrize(
    ("kwargs", "env", "words"),
    [
        ({}, {}, "choose a model"),
        ({"provider": "gpt"}, {}, "unknown AI provider"),
        ({"model": "m"}, {"CSFV_AI_OPTIONS": "{bad"}, "not valid JSON"),
        ({"model": "m"}, {"CSFV_AI_OPTIONS": "[1]"}, "JSON object"),
    ],
)
def test_bad_settings_are_explained(
    kwargs: dict[str, str], env: dict[str, str], words: str
) -> None:
    with pytest.raises(AIConfigError, match=words):
        settings_from(env=env, **kwargs)


def test_a_reply_cut_off_while_thinking_says_why() -> None:
    with stub_server() as s:
        s.reply = ""
        s.finish = "length"
        j = OpenAICompatJudge(model="m", endpoint=s.url).support("c", "p", CTX)
    assert j.verdict == "unclear" and "ran out of room" in j.rationale
