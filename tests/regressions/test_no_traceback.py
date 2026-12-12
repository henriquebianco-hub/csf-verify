"""No input may produce a traceback: CLI input errors are one line and exit 2."""

from __future__ import annotations

import subprocess
import sys
from pathlib import Path

import pytest

from csf_verify.examples import example_dir

CLI = Path(sys.executable).with_name("csf-verify")
pytestmark = pytest.mark.skipif(not CLI.exists(), reason="the csf-verify script is not installed")


def _base_args(out: Path) -> list[str]:
    d = example_dir()
    return [
        "check",
        str(d / "clean" / "analysis-uc2-clean.xlsx"),
        "--use-case",
        "uc2",
        "--sources",
        str(d / "sources"),
        "--register",
        str(d / "register.csv"),
        "--risk-register",
        str(d / "sources" / "risk-register.csv"),
        "--records",
        str(d / "inventory.csv"),
        "--out",
        str(out),
    ]


def _run(args: list[str]) -> subprocess.CompletedProcess[str]:
    return subprocess.run([str(CLI), *args], capture_output=True, text=True, timeout=90)


def _assert_input_error(result: subprocess.CompletedProcess[str], needle: str = "") -> None:
    output = result.stdout + result.stderr
    assert "Traceback" not in output
    assert result.returncode == 2, output
    if needle:
        assert needle in output, output


def test_invalid_citation_regex_is_a_friendly_error(tmp_path: Path) -> None:
    org = tmp_path / "bad-regex.yaml"
    org.write_text("citations:\n  patterns:\n    policy: '('\n", encoding="utf-8")
    result = _run([*_base_args(tmp_path / "out"), "--org-config", str(org)])
    _assert_input_error(result, "regular expression")


def test_invalid_claim_pattern_is_a_friendly_error(tmp_path: Path) -> None:
    org = tmp_path / "bad-claim.yaml"
    org.write_text(
        "record_checks:\n"
        "  - id: x\n"
        "    description: x\n"
        "    record_set: inventory\n"
        "    columns: [G]\n"
        "    claim_pattern: '('\n"
        "    field: support_end\n"
        "    op: date_on_or_after\n"
        "    value: '2026-01-01'\n",
        encoding="utf-8",
    )
    result = _run([*_base_args(tmp_path / "out"), "--org-config", str(org)])
    _assert_input_error(result, "regular expression")


def test_invalid_yaml_is_a_friendly_error(tmp_path: Path) -> None:
    org = tmp_path / "bad.yaml"
    org.write_text(":\n", encoding="utf-8")
    result = _run([*_base_args(tmp_path / "out"), "--org-config", str(org)])
    _assert_input_error(result)


def test_invalid_use_case_is_a_friendly_error(tmp_path: Path) -> None:
    args = _base_args(tmp_path / "out")
    args[args.index("uc2")] = "uc9"
    _assert_input_error(_run(args))


def test_invalid_fail_on_is_a_friendly_error(tmp_path: Path) -> None:
    _assert_input_error(_run([*_base_args(tmp_path / "out"), "--fail-on", "nope"]))


def test_missing_analysis_is_a_friendly_error(tmp_path: Path) -> None:
    args = _base_args(tmp_path / "out")
    args[1] = str(tmp_path / "does-not-exist.xlsx")
    _assert_input_error(_run(args))


def test_missing_record_file_is_a_friendly_error(tmp_path: Path) -> None:
    args = _base_args(tmp_path / "out")
    args[args.index("--records") + 1] = str(tmp_path / "does-not-exist.csv")
    _assert_input_error(_run(args))
