"""The entry point the browser page calls (in Pyodide). Plain Python, no Typer, no network.

The page writes the chosen files into Pyodide's in-memory file system, calls ``check`` with a
JSON request naming them, and reads the outputs back from ``out_dir``. Nothing leaves the
browser tab.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import yaml

from csf_verify import __version__
from csf_verify.bugreport import FILE_NAME as BUG_REPORT
from csf_verify.bugreport import bug_report_bytes
from csf_verify.engine import RunInputs, RunResult, run
from csf_verify.examples import browser_example
from csf_verify.loaders import InputFile
from csf_verify.outputs import FORMATS, render_outputs
from csf_verify.profiles import IDS_ONLY

SINGLE = (
    "analysis",
    "register",
    "risk_register",
    "community_profile",
    "org_config",
    "ai_register",
    "assumptions",
)
MULTI = ("sources", "records")
USE_CASES = ("uc1", "uc2", "uc3", IDS_ONLY)
VARIANTS = ("full", "abbreviated")
MIME = {
    ".html": "text/html",
    ".md": "text/markdown",
    ".json": "application/json",
    ".sarif": "application/sarif+json",
    ".xlsx": "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
}


def _file(item: dict[str, str]) -> InputFile:
    return InputFile(name=Path(item["name"]).name, data=Path(item["path"]).read_bytes())


def inputs_from(request: dict[str, Any]) -> RunInputs:
    """Run inputs from a request: ``{"use_case", "prompt_variant", "files": {role: [...]}}``,
    each file ``{"name", "path"}``. The example is checked the same way: the page first puts
    its files in the file pickers (``example_files``)."""
    use_case = request.get("use_case", "uc2")
    variant = request.get("prompt_variant", "full")
    if use_case not in USE_CASES:
        raise ValueError(f"unknown use case {use_case!r}; use uc1, uc2, uc3 or ids")
    if variant not in VARIANTS:
        raise ValueError(f"unknown prompt variant {variant!r}; use full or abbreviated")
    files: dict[str, list[dict[str, str]]] = request.get("files", {})
    if not files.get("analysis"):
        raise ValueError("choose the AI-generated analysis to check")
    if use_case == IDS_ONLY:  # only the analysis is read; the page hides the other pickers
        files = {"analysis": files["analysis"]}
    single = {role: _file(files[role][0]) for role in SINGLE if files.get(role)}
    sources = [_file(f) for f in files.get("sources", [])]
    return RunInputs(
        analysis=single["analysis"],
        use_case=use_case,
        prompt_variant=variant,
        register=single.get("register"),
        risk_register=single.get("risk_register"),
        community_profile=single.get("community_profile"),
        org_config=single.get("org_config"),
        ai_register=single.get("ai_register"),
        assumptions=single.get("assumptions"),
        sources=sources or None,
        records=[_file(f) for f in files.get("records", [])],
    )


def _bug_report(
    out: Path, inputs: RunInputs, result: RunResult | None, error: BaseException | None
) -> dict[str, str]:
    """Write the redacted bug report (no text from the user's files) next to the outputs."""
    path = out / BUG_REPORT
    path.write_bytes(bug_report_bytes(inputs, result, error))
    return {"name": BUG_REPORT, "path": str(path), "mime": MIME[".json"]}


def _clear(out_dir: str) -> Path:
    out = Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)
    for old in out.iterdir():
        old.unlink()
    return out


def check(request_json: str, out_dir: str = "/csfv/out") -> str:
    """Run the checks and write every output into ``out_dir``. Returns JSON: on success
    ``{"ok": true, "summary": {...}, "outputs": [{"name", "path", "mime"}], "bug_report":
    {...}}``, otherwise ``{"ok": false, "error": "...", "details": [...], "bug_report": ...}``
    for a problem with the inputs. ``bug_report`` is the redacted ``bug-report.json`` (null
    when the request itself was malformed)."""
    try:
        inputs = inputs_from(json.loads(request_json))
    except (ValueError, yaml.YAMLError) as exc:
        lines = [line.rstrip() for line in str(exc).strip().splitlines()] or [type(exc).__name__]
        return json.dumps(
            {"ok": False, "error": lines[0], "details": lines[1:8], "bug_report": None}
        )
    try:
        result = run(inputs)
    except Exception as exc:
        out = _clear(out_dir)
        bug = _bug_report(out, inputs, None, exc)
        if isinstance(exc, (ValueError, yaml.YAMLError)):
            lines = [line.rstrip() for line in str(exc).strip().splitlines()]
            lines = lines or [type(exc).__name__]
        else:  # an internal error: the page says so, and the bug report says where
            lines = [f"internal error ({type(exc).__name__}). Please report it."]
        return json.dumps(
            {"ok": False, "error": lines[0], "details": lines[1:8], "bug_report": bug}
        )
    out = _clear(out_dir)
    outputs = []
    for name, data in render_outputs(result.report, list(FORMATS), inputs.analysis):
        (out / name).write_bytes(data)
        outputs.append({"name": name, "path": str(out / name), "mime": MIME[Path(name).suffix]})
    report = result.report
    summary = {
        "analysis": inputs.analysis.name,
        "use_case": report.run.use_case,
        "prompt_variant": report.run.prompt_variant,
        "total": report.summary.total,
        "by_severity": report.summary.by_severity,
        "not_run": len(report.run.not_run),
        "tool_version": __version__,
    }
    bug = _bug_report(out, inputs, result, None)
    return json.dumps({"ok": True, "summary": summary, "outputs": outputs, "bug_report": bug})


def example_files(use_case: str) -> str:
    """The example's files for the page's file pickers, as JSON ``[{role, name, path}]``; the
    page reads each path from Pyodide's file system."""
    return json.dumps(browser_example(use_case))
