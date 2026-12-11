"""The Python entry point of the browser page (csf_verify.browser), run here in CPython."""

from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

import pytest

from csf_verify.browser import check
from csf_verify.examples import demo_inputs, example_dir
from csf_verify.web import BUNDLED, PYODIDE_PACKAGES

EXAMPLE = example_dir()


def _check(request: dict[str, object], out: Path) -> dict[str, object]:
    result: dict[str, object] = json.loads(check(json.dumps(request), str(out)))
    return result


def _findings(path: Path) -> list[object]:
    data = json.loads(path.read_text("utf-8"))
    return [(f["rule_id"], f["location"], f["message"]) for f in data["findings"]]


def _expected(use_case: str) -> Path:
    sub = "expected" if use_case == "uc2" else f"{use_case}/expected"
    return EXAMPLE / sub / "findings.json"


@pytest.mark.parametrize("use_case", ["uc1", "uc2", "uc3"])
def test_example_reproduces_the_expected_reports_byte_for_byte(
    use_case: str, tmp_path: Path
) -> None:
    """The browser page's entry point writes exactly the command line's files."""
    result = _check({"example": use_case}, tmp_path)
    assert result["ok"], result
    names = {o["name"] for o in result["outputs"]}  # type: ignore[attr-defined]
    assert ("analysis-uc2.annotated.xlsx" in names) == (use_case == "uc2")
    for name in ("findings.json", "findings.sarif", "report.md", "report.html"):
        expected = _expected(use_case).with_name(name)
        assert (tmp_path / name).read_bytes() == expected.read_bytes(), name


def test_chosen_files_give_the_same_findings_as_the_command_line(tmp_path: Path) -> None:
    """The page writes each chosen file to its own folder and names it in the request."""
    inputs = demo_inputs()
    files: dict[str, list[dict[str, str]]] = {}

    def add(role: str, f: object) -> None:
        name = f.name  # type: ignore[attr-defined]
        folder = tmp_path / "in" / role / str(len(files.get(role, [])))
        folder.mkdir(parents=True)
        (folder / name).write_bytes(f.data)  # type: ignore[attr-defined]
        files.setdefault(role, []).append({"name": name, "path": str(folder / name)})

    for role in ("analysis", "register", "risk_register", "org_config"):
        add(role, getattr(inputs, role))
    for role in ("sources", "records"):
        for f in getattr(inputs, role) or []:
            add(role, f)
    request = {"use_case": "uc2", "prompt_variant": "full", "files": files}
    result = _check(request, tmp_path / "out")
    assert result["ok"], result
    assert result["summary"]["total"] == 30  # type: ignore[index]
    assert _findings(tmp_path / "out" / "findings.json") == _findings(_expected("uc2"))


def test_reruns_replace_the_previous_outputs(tmp_path: Path) -> None:
    _check({"example": "uc2"}, tmp_path)
    _check({"example": "uc1"}, tmp_path)
    assert not (tmp_path / "analysis-uc2.annotated.xlsx").exists()


@pytest.mark.parametrize(
    ("request_", "message"),
    [
        ({"use_case": "uc2", "files": {}}, "choose the AI-generated analysis"),
        ({"use_case": "uc9", "files": {}}, "unknown use case"),
        ({"use_case": "uc2", "prompt_variant": "short", "files": {}}, "unknown prompt variant"),
        ({"example": "uc9"}, "unknown example"),
    ],
)
def test_bad_requests_are_explained(
    request_: dict[str, object], message: str, tmp_path: Path
) -> None:
    result = _check(request_, tmp_path)
    assert not result["ok"]
    assert message in str(result["error"])


def test_unreadable_analysis_is_explained_not_raised(tmp_path: Path) -> None:
    bad = tmp_path / "analysis.xlsx"
    bad.write_bytes(b"not a workbook")
    files = {"analysis": [{"name": "analysis.xlsx", "path": str(bad)}]}
    result = _check({"use_case": "uc2", "files": files}, tmp_path / "out")
    assert not result["ok"]
    assert result["error"]


def test_only_modules_the_browser_has_are_imported(tmp_path: Path) -> None:
    """Everything the checks import is in the bundle or ships with Pyodide (no Typer, no
    RapidFuzz, nothing compiled that Pyodide lacks)."""
    code = (
        "import json, sys\n"
        "before = {m.split('.')[0] for m in sys.modules}\n"
        "from csf_verify.browser import check\n"
        "for uc in ('uc1', 'uc2', 'uc3'):\n"
        f"    check(json.dumps({{'example': uc}}), {str(tmp_path)!r})\n"
        "names = {m.split('.')[0] for m in sys.modules} - before - set(sys.stdlib_module_names)\n"
        "print(json.dumps(sorted(n for n in names if not n.startswith('_')"
        " and n != 'cython_runtime')))\n"
    )
    out = subprocess.run([sys.executable, "-c", code], capture_output=True, text=True, check=True)
    imported = set(json.loads(out.stdout))
    available = set(BUNDLED) | {m for mods in PYODIDE_PACKAGES.values() for m in mods}
    assert imported <= available, imported - available
    assert "csf_verify" in imported
