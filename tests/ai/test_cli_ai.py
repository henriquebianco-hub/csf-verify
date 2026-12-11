"""`csf-verify check --ai` and `csf-verify ai eval` end to end, against the stand-in server."""

from __future__ import annotations

import json
import re
from pathlib import Path

import pytest
from typer.testing import CliRunner

from csf_verify.cli import app
from tests.ai.stub import stub_server
from tests.conftest import EXAMPLE

CLEAN = EXAMPLE / "clean" / "analysis-uc2-clean.xlsx"


def _args(analysis: Path, out: Path, url: str, *extra: str) -> list[str]:
    return [
        "check", str(analysis), "--use-case", "uc2",
        "--sources", str(EXAMPLE / "sources"), "--register", str(EXAMPLE / "register.csv"),
        "--org-config", str(EXAMPLE / "csf-verify.org.yaml"),
        "--out", str(out), "--format", "json,md,html",
        "--ai", "--ai-model", "stub-model", "--ai-endpoint", url, *extra,
    ]  # fmt: skip


@pytest.fixture(autouse=True)
def _in_tmp(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.chdir(tmp_path)  # the cache folder is created here
    monkeypatch.setenv("OPENAI_API_KEY", "sk-never-written")


def test_ai_findings_are_advisory_and_recorded(tmp_path: Path) -> None:
    with stub_server() as s:
        result = CliRunner().invoke(app, _args(CLEAN, tmp_path / "out", s.url, "--fail-on", "info"))
    # The clean example has no baseline findings; AI findings never decide the exit status.
    assert result.exit_code == 0, result.output
    assert "Nothing leaves your computer" in result.output
    report = json.loads((tmp_path / "out" / "findings.json").read_text("utf-8"))
    layers = {f["layer"] for f in report["findings"]}
    assert layers == {"ai-advisory"}
    assert report["summary"]["by_layer"]["ai-advisory"] == len(report["findings"]) > 0
    ai = report["run"]["ai"]
    assert ai["model"] == "stub-model" and ai["provider"] == "ollama"
    assert ai["calls"] == len(s.requests) and ai["cached"] == 0
    assert any(p["id"] == "ai-advisory.uc2" for p in report["run"]["profiles"])
    md = (tmp_path / "out" / "report.md").read_text("utf-8")
    assert "| AI model | stub-model (ollama)" in md
    html = (tmp_path / "out" / "report.html").read_text("utf-8")
    assert "AI-assisted, advisory" in html
    for path in [*(tmp_path / "out").iterdir(), tmp_path / ".csf-verify-cache" / "ai.sqlite"]:
        assert b"sk-never-written" not in path.read_bytes()
        assert s.url.encode() not in path.read_bytes()


def test_rerun_answers_from_the_cache(tmp_path: Path) -> None:
    with stub_server() as s:
        CliRunner().invoke(app, _args(CLEAN, tmp_path / "a", s.url))
        asked = len(s.requests)
        result = CliRunner().invoke(app, _args(CLEAN, tmp_path / "b", s.url))
        assert len(s.requests) == asked  # nothing asked again
    assert f"0 questions asked, {asked} answers from the cache" in result.output
    a = json.loads((tmp_path / "a" / "findings.json").read_text("utf-8"))["findings"]
    b = json.loads((tmp_path / "b" / "findings.json").read_text("utf-8"))["findings"]
    assert a == b


def test_limit_and_no_cache(tmp_path: Path) -> None:
    with stub_server() as s:
        result = CliRunner().invoke(
            app, _args(CLEAN, tmp_path / "out", s.url, "--ai-limit", "3", "--no-ai-cache")
        )
    assert len(s.requests) == 3
    assert "the --ai-limit was reached" in result.output
    assert not (tmp_path / ".csf-verify-cache").exists()
    assert json.loads((tmp_path / "out" / "findings.json").read_text("utf-8"))["run"]["ai"][
        "limit_reached"
    ]


def test_ai_needs_sources_and_a_model(tmp_path: Path) -> None:
    no_sources = CliRunner().invoke(app, ["check", str(CLEAN), "--ai", "--ai-model", "m"])
    plain = re.sub(r"\x1b\[[0-9;]*m", "", no_sources.output)  # Rich colours the usage error
    assert no_sources.exit_code == 2 and "--sources" in plain
    no_model = CliRunner().invoke(
        app, ["check", str(CLEAN), "--sources", str(EXAMPLE / "sources"), "--ai"]
    )
    assert no_model.exit_code == 2 and "choose a model" in no_model.output


def test_unreachable_model_stops_with_advice(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setattr("time.sleep", lambda s: None)
    result = CliRunner().invoke(app, _args(CLEAN, tmp_path / "out", "http://127.0.0.1:9/v1"))
    assert result.exit_code == 2
    assert "the AI-assisted checks stopped: Could not reach" in result.output
    assert "Run without --ai" in result.output


def test_without_ai_nothing_changes(tmp_path: Path) -> None:
    result = CliRunner().invoke(app, ["check", str(CLEAN), "--out", str(tmp_path / "out")])
    report = json.loads((tmp_path / "out" / "findings.json").read_text("utf-8"))
    assert result.exit_code == 0 and "ai" not in report["run"]
    assert not any(p["id"].startswith("ai-advisory") for p in report["run"]["profiles"])


def test_eval_reports_agreement(tmp_path: Path) -> None:
    out = tmp_path / "eval.json"
    with stub_server() as s:
        result = CliRunner().invoke(
            app,
            ["ai", "eval", "--ai-model", "stub-model", "--ai-endpoint", s.url, "--out", str(out)],
        )
    assert result.exit_code == 0, result.output
    assert len(s.requests) == 33
    assert "Model stub-model: agrees with" in result.output
    assert "Unsupported claims caught:" in result.output
    data = json.loads(out.read_text("utf-8"))
    assert data["model"] == "stub-model" and len(data["cases"]) == 33
    assert {c["expected"] for c in data["cases"]} == {
        "supports", "partially_supports", "does_not_support"
    }  # fmt: skip
