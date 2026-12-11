"""`csf-verify demo` is an ordinary `check` on example files you can open and rerun."""

from __future__ import annotations

import shlex
from pathlib import Path

import pytest
from typer.testing import CliRunner

from csf_verify.cli import app
from csf_verify.examples import EXAMPLE_FILES, check_args, example_dir
from tests.helpers import same_output

OUTPUTS = ("findings.json", "findings.sarif", "report.md", "report.html")


@pytest.mark.parametrize("use_case", ["uc1", "uc2", "uc3"])
def test_the_printed_check_command_gives_the_same_reports(
    tmp_path: Path, use_case: str, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.chdir(tmp_path)
    demo = CliRunner().invoke(app, ["demo", "--use-case", use_case, "--out", "demo"])
    assert demo.exit_code == 0, demo.output
    line = next(x for x in demo.output.splitlines() if x.startswith("  csf-verify check "))
    args = shlex.split(line.strip())[2:]
    assert args[args.index("--out") + 1] == "demo"
    args[args.index("--out") + 1] = "mine"  # the user reruns it into their own folder
    mine = CliRunner().invoke(app, ["check", *args])
    assert mine.exit_code == 0, mine.output
    for name in OUTPUTS:
        assert same_output(tmp_path / "mine" / name, tmp_path / "demo" / name), name
    assert (tmp_path / "demo" / "example-files" / "README.md").is_file()


def test_every_example_file_exists() -> None:
    for files in EXAMPLE_FILES.values():
        for rels in files.values():
            for rel in rels:
                assert (example_dir() / rel).exists(), rel


def test_examples_command_copies_the_files(tmp_path: Path) -> None:
    out = tmp_path / "ex"
    result = CliRunner().invoke(app, ["examples", "--out", str(out)])
    assert result.exit_code == 0, result.output
    for use_case in EXAMPLE_FILES:
        for arg in check_args(use_case, out):
            if arg.startswith(str(out)):
                assert Path(arg).exists(), arg
    assert result.output.count("csf-verify check ") == 3


def test_clean_demo_has_no_findings(tmp_path: Path) -> None:
    result = CliRunner().invoke(app, ["demo", "--clean", "--out", str(tmp_path)])
    assert result.exit_code == 0, result.output
    assert "0 findings" in result.output
