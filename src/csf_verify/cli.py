"""Command line interface."""

from __future__ import annotations

import dataclasses
import os
import shlex
from pathlib import Path
from typing import Annotated

import typer
import yaml

from csf_verify import __version__
from csf_verify.ai.cache import DEFAULT_PATH as AI_CACHE
from csf_verify.ai.cache import CachedJudge
from csf_verify.ai.config import AIConfigError, destination, make_judge, settings_from
from csf_verify.ai.judge import JudgeError
from csf_verify.bugreport import FILE_NAME as BUG_REPORT
from csf_verify.bugreport import bug_report_bytes
from csf_verify.engine import RunInputs, RunResult, run
from csf_verify.examples import (
    DEMO_USE_CASES,
    check_args,
    copy_examples,
    files_in,
)
from csf_verify.loaders import InputFile
from csf_verify.models import SEVERITY_RANK, FindingsReport
from csf_verify.outputs import FORMATS, render_outputs
from csf_verify.profiles import IDS_ONLY, available_profiles, load_profile
from csf_verify.report.json import from_json

app = typer.Typer(
    help="Check AI-generated NIST CSF 2.0 analyses with checks derived from NIST SP 1353's use "
    "cases, the CSF 2.0 Core and your own records.",
    no_args_is_help=True,
    add_completion=False,
)
profiles_app = typer.Typer(help="List profiles.", no_args_is_help=True)
rules_app = typer.Typer(help="Explain rules.", no_args_is_help=True)
app.add_typer(profiles_app, name="profiles")
app.add_typer(rules_app, name="rules")


def _show_version(value: bool) -> None:
    if value:
        typer.echo(f"csf-verify {__version__}")
        raise typer.Exit()


@app.callback()
def _main(
    version: Annotated[
        bool,
        typer.Option(
            "--version",
            callback=_show_version,
            is_eager=True,
            help="Show the version and exit.",
        ),
    ] = False,
) -> None:
    """Check AI-generated NIST CSF 2.0 analyses with checks derived from NIST SP 1353's use
    cases, the CSF 2.0 Core and your own records."""


USE_CASES = ("uc1", "uc2", "uc3", IDS_ONLY)
PROMPT_VARIANTS = ("full", "abbreviated")
DOCS = "https://henriquebianco-hub.github.io/csf-verify"
TROUBLESHOOTING = f"{DOCS}/guide/troubleshooting/"
REPORTING = f"{DOCS}/guide/reporting-a-problem/"


def _ai_judge(
    provider: str | None,
    model: str | None,
    endpoint: str | None,
    limit: int | None,
    use_cache: bool,
) -> tuple[CachedJudge, str]:
    try:
        settings = settings_from(provider, model, endpoint)
    except AIConfigError as exc:
        typer.echo(f"csf-verify: {exc}", err=True)
        raise typer.Exit(2) from None
    typer.echo(destination(settings), err=True)

    def progress(n: int) -> None:
        typer.echo(
            f"\r  asked the model {n} question{'s' if n != 1 else ''}...", err=True, nl=False
        )

    judge = CachedJudge(
        make_judge(settings),
        path=AI_CACHE if use_cache else None,
        limit=limit,
        on_call=progress,
    )
    return judge, settings.provider


def _write_bug_report(
    out: Path,
    inputs: RunInputs,
    result: RunResult | None = None,
    error: BaseException | None = None,
) -> None:
    out.mkdir(parents=True, exist_ok=True)
    path = out / BUG_REPORT
    path.write_bytes(bug_report_bytes(inputs, result, error))
    typer.echo(
        f"Wrote {path}: a summary for a bug report, with no text from your files. "
        "Read it before you share it.",
        err=error is not None,
    )
    typer.echo(f"How to report a problem: {REPORTING}", err=error is not None)


def _run_or_explain(inputs: RunInputs, bug_out: Path | None = None) -> RunResult:
    """Run the checks; turn a problem with the inputs into one clear line and exit status 2.
    With ``bug_out``, a run that stops also writes the redacted bug report there."""
    try:
        return run(inputs)
    except JudgeError as exc:
        typer.echo(f"\ncsf-verify: the AI-assisted checks stopped: {exc}", err=True)
        typer.echo("Run without --ai for the deterministic checks only.", err=True)
        if bug_out is not None:
            _write_bug_report(bug_out, inputs, error=exc)
        raise typer.Exit(2) from None
    except (ValueError, yaml.YAMLError) as exc:
        lines = [line.rstrip() for line in str(exc).strip().splitlines()] or [type(exc).__name__]
        typer.echo(f"csf-verify could not check {inputs.analysis.name}: {lines[0]}", err=True)
        for line in lines[1:8]:  # YAML and config errors explain themselves over a few lines
            typer.echo(f"  {line}", err=True)
        typer.echo(f"See {TROUBLESHOOTING} for common causes and fixes.", err=True)
        if bug_out is not None:
            _write_bug_report(bug_out, inputs, error=exc)
        else:
            typer.echo(_REPORT_HINT, err=True)
        raise typer.Exit(2) from None
    except Exception as exc:
        typer.echo(f"csf-verify stopped with an internal error ({type(exc).__name__}).", err=True)
        if bug_out is not None:
            _write_bug_report(bug_out, inputs, error=exc)
        else:
            typer.echo(_REPORT_HINT, err=True)
        raise


_REPORT_HINT = (
    "If you think csf-verify is wrong, run the same command with --report-bug and see "
    f"{REPORTING}: your files never need to leave your computer."
)


def _source_date_epoch() -> int | None:
    value = os.environ.get("SOURCE_DATE_EPOCH")
    return int(value) if value and value.isdigit() else None


def _files_or_folder(path: Path) -> list[InputFile]:
    return files_in(path) if path.is_dir() else [InputFile.from_path(path)]


def write_reports(
    report: FindingsReport,
    out: Path,
    formats: list[str],
    analysis: InputFile | None = None,
) -> list[Path]:
    """Write the selected outputs (see ``render_outputs``) to ``out``."""
    out.mkdir(parents=True, exist_ok=True)
    written: list[Path] = []
    for name, data in render_outputs(report, formats, analysis):
        path = out / name
        path.write_bytes(data)
        written.append(path)
    return written


def _exit_code(report: FindingsReport, fail_on: str) -> int:
    if fail_on == "none":
        return 0
    limit = SEVERITY_RANK[fail_on]
    # AI-assisted findings are advisory: they never decide the exit status.
    return (
        1
        if any(
            SEVERITY_RANK[f.severity] <= limit for f in report.findings if f.layer != "ai-advisory"
        )
        else 0
    )


def _summary(report: FindingsReport, written: list[Path]) -> None:
    s = report.summary
    units = "identifier mentions" if report.run.use_case == IDS_ONLY else "rows"
    typer.echo(
        f"Checked {report.run.analysis.rows_checked} {units}: {s.total} findings "
        f"({s.by_severity['error']} errors, {s.by_severity['warning']} warnings, "
        f"{s.by_severity['info']} info)."
    )
    ai = report.run.ai
    if ai is not None:
        typer.echo(
            f"Of these, {s.by_layer['ai-advisory']} are AI-assisted (advisory), from "
            f"{ai.model}: {ai.calls} questions asked, {ai.cached} answers from the cache."
        )
        if ai.limit_reached:
            typer.echo("Note: the --ai-limit was reached, so some citations were not checked.")
    for notice in report.run.notices:
        typer.echo(f"Note: {notice}")
    for path in written:
        typer.echo(f"Wrote {path}")


def _parse_formats(value: str) -> list[str]:
    formats = [f.strip() for f in value.split(",") if f.strip()]
    bad = [f for f in formats if f not in FORMATS]
    if bad:
        raise typer.BadParameter(f"unknown format {', '.join(bad)}; use {', '.join(FORMATS)}")
    return formats


@app.command()
def check(
    analysis: Annotated[
        Path,
        typer.Argument(
            exists=True,
            dir_okay=False,
            help="The AI-generated analysis: .xlsx or .csv (UC2, UC3), .docx or .md (UC1).",
        ),
    ],
    use_case: Annotated[
        str,
        typer.Option(
            help="SP 1353 use case: uc1, uc2 or uc3. Or ids: check only the CSF outcome "
            "identifiers in any file (.xlsx, .csv, .docx, .md, .txt, .json), such as a gap "
            "analysis that did not come from an SP 1353 prompt."
        ),
    ] = "uc2",
    prompt_variant: Annotated[
        str, typer.Option(help="full (NIST's full prompt) or abbreviated.")
    ] = "full",
    sources: Annotated[
        list[Path] | None,
        typer.Option(
            exists=True,
            help="The organization's source documents: a folder, or a file. Repeat for more.",
        ),
    ] = None,
    register: Annotated[
        Path | None,
        typer.Option(
            exists=True,
            dir_okay=False,
            help="The organization's source register CSV (id,title,path,type).",
        ),
    ] = None,
    records: Annotated[
        list[Path] | None,
        typer.Option(
            exists=True,
            dir_okay=False,
            help="System-of-record file (CSV or XLSX); repeat for more.",
        ),
    ] = None,
    risk_register: Annotated[
        Path | None,
        typer.Option(
            exists=True, dir_okay=False, help="The organization's risk register (CSV or XLSX)."
        ),
    ] = None,
    community_profile: Annotated[
        Path | None,
        typer.Option(
            exists=True,
            dir_okay=False,
            help="UC3: a community profile on NIST's CSF 2.0 Community Profile template (XLSX "
            "or CSV); every outcome it selects should be in the Target Profile.",
        ),
    ] = None,
    org_config: Annotated[
        Path | None,
        typer.Option(
            exists=True, dir_okay=False, help="Organization config (csf-verify.org.yaml)."
        ),
    ] = None,
    ai_register: Annotated[
        Path | None,
        typer.Option(
            exists=True,
            dir_okay=False,
            help="The analysis's source register, if not a sheet of the workbook.",
        ),
    ] = None,
    assumptions: Annotated[
        Path | None,
        typer.Option(
            exists=True,
            dir_okay=False,
            help="The analysis's assumptions table, if not a sheet of the workbook.",
        ),
    ] = None,
    profile: Annotated[
        list[str] | None,
        typer.Option(help="Extra profile to apply on top of the baseline; repeat for more."),
    ] = None,
    out: Annotated[Path, typer.Option(help="Output folder.")] = Path("csf-verify-report"),
    formats: Annotated[
        str,
        typer.Option("--format", help="Comma-separated outputs: html, md, json, sarif, xlsx."),
    ] = "html,md,json,sarif,xlsx",
    fail_on: Annotated[
        str,
        typer.Option(
            help="Exit 1 when a finding has this severity or worse: error, warning, info, none."
        ),
    ] = "error",
    ai: Annotated[
        bool,
        typer.Option(
            "--ai",
            help="Also run the optional AI-assisted checks (advisory): does each cited passage "
            "support its claim? Needs --sources and a model (see --ai-model).",
        ),
    ] = False,
    ai_provider: Annotated[
        str | None,
        typer.Option(help="ollama (default), openai-compatible or anthropic."),
    ] = None,
    ai_model: Annotated[
        str | None,
        typer.Option(help="Model name, for example qwen3.5:4b (Ollama) or claude-haiku-5-5."),
    ] = None,
    ai_endpoint: Annotated[
        str | None,
        typer.Option(help="API address, if not the provider's default (Ollama: localhost)."),
    ] = None,
    ai_limit: Annotated[
        int | None,
        typer.Option(min=1, help="Ask the model at most this many questions (cost control)."),
    ] = None,
    ai_cache: Annotated[
        bool,
        typer.Option(
            "--ai-cache/--no-ai-cache",
            help="Reuse earlier answers from .csf-verify-cache/ai.sqlite in this folder.",
        ),
    ] = True,
    report_bug: Annotated[
        bool,
        typer.Option(
            "--report-bug",
            help="Also write bug-report.json to the output folder: the shape of the run (rule "
            "IDs, cells, outcome IDs, status words) with no text from your files, to attach to "
            "a bug report. Written even when the check stops with an error.",
        ),
    ] = False,
) -> None:
    """Check an analysis and write the reports."""
    if fail_on not in ("error", "warning", "info", "none"):
        raise typer.BadParameter("use error, warning, info or none", param_hint="--fail-on")
    if use_case not in USE_CASES:
        raise typer.BadParameter(f"use {' or '.join(USE_CASES)}", param_hint="--use-case")
    if prompt_variant not in PROMPT_VARIANTS:
        raise typer.BadParameter(
            f"use {' or '.join(PROMPT_VARIANTS)}", param_hint="--prompt-variant"
        )
    if use_case == IDS_ONLY:
        extra = [
            name
            for name, given in (
                ("--sources", sources),
                ("--register", register),
                ("--records", records),
                ("--risk-register", risk_register),
                ("--org-config", org_config),
                ("--ai-register", ai_register),
                ("--assumptions", assumptions),
                ("--ai", ai),
            )
            if given
        ]
        if extra:
            raise typer.BadParameter(
                f"--use-case ids checks only the CSF identifiers in the file; it does not use "
                f"{', '.join(extra)}",
                param_hint="--use-case",
            )
    inputs = RunInputs(
        analysis=InputFile.from_path(analysis),
        use_case=use_case,
        prompt_variant=prompt_variant,
        extra_profiles=list(profile or []),
        register=InputFile.from_path(register) if register else None,
        sources=[f for p in sources for f in _files_or_folder(p)] if sources else None,
        records=[InputFile.from_path(p) for p in records or []],
        risk_register=InputFile.from_path(risk_register) if risk_register else None,
        community_profile=(InputFile.from_path(community_profile) if community_profile else None),
        org_config=InputFile.from_path(org_config) if org_config else None,
        ai_register=InputFile.from_path(ai_register) if ai_register else None,
        assumptions=InputFile.from_path(assumptions) if assumptions else None,
        source_date_epoch=_source_date_epoch(),
    )
    judge = None
    if ai:
        if not sources:
            raise typer.BadParameter(
                "the AI-assisted checks read the cited passages: add --sources", param_hint="--ai"
            )
        judge, provider = _ai_judge(ai_provider, ai_model, ai_endpoint, ai_limit, ai_cache)
        inputs = dataclasses.replace(inputs, judge=judge, ai_provider=provider)
    try:
        result = _run_or_explain(inputs, out if report_bug else None)
    finally:
        if judge is not None:
            judge.close()
    if judge is not None:
        typer.echo("", err=True)  # end the progress line
    written = write_reports(result.report, out, _parse_formats(formats), inputs.analysis)
    _summary(result.report, written)
    if report_bug:
        _write_bug_report(out, inputs, result)
    raise typer.Exit(_exit_code(result.report, fail_on))


@app.command()
def demo(
    out: Annotated[Path, typer.Option(help="Output folder.")] = Path("csf-verify-demo"),
    use_case: Annotated[
        str,
        typer.Option(
            help="Which example: uc1 (Governance Review), uc2 (Current State) or uc3 "
            "(Target State)."
        ),
    ] = "uc2",
    clean: Annotated[
        bool, typer.Option("--clean", help="Use the clean analysis, with every mistake corrected.")
    ] = False,
) -> None:
    """Try csf-verify on the fictional example: an ordinary `check` on files you can open.

    The example files are copied to OUT/example-files, and the exact `csf-verify check` command
    is printed and run, so you can run it yourself or change it.
    """
    if use_case not in DEMO_USE_CASES:
        raise typer.BadParameter(f"use {' or '.join(DEMO_USE_CASES)}", param_hint="--use-case")
    folder = copy_examples(out / "example-files")
    args = [*check_args(use_case, folder, clean), "--out", str(out), "--fail-on", "none"]
    typer.echo("The example files (fictional, with mistakes planted on purpose) are in")
    typer.echo(f"  {folder}")
    typer.echo("Running:")
    typer.echo(f"  csf-verify check {shlex.join(_shorter(a) for a in args)}")
    typer.echo("")
    code = typer.main.get_command(app).main(["check", *args], standalone_mode=False)
    if code:
        raise typer.Exit(code)


def _shorter(arg: str) -> str:
    """A path relative to the current folder when that is shorter, for the printed command."""
    try:
        rel = os.path.relpath(arg)
    except ValueError:  # another drive on Windows
        return arg
    return rel if len(rel) < len(arg) and not rel.startswith("..") else arg


@app.command()
def examples(
    out: Annotated[Path, typer.Option(help="Folder to copy the example files into.")] = Path(
        "csf-verify-examples"
    ),
) -> None:
    """Copy the fictional example files to a folder, to try csf-verify on them."""
    folder = copy_examples(out)
    typer.echo(f"Copied the example files to {folder}. See README.md there. To check them:")
    for uc in DEMO_USE_CASES:
        typer.echo(f"  csf-verify check {shlex.join(_shorter(a) for a in check_args(uc, folder))}")


@app.command()
def report(
    findings: Annotated[
        Path,
        typer.Argument(exists=True, dir_okay=False, help="A findings.json written by csf-verify."),
    ],
    out: Annotated[Path, typer.Option(help="Output folder.")] = Path("csf-verify-report"),
    formats: Annotated[
        str, typer.Option("--format", help="Comma-separated outputs: html, md, sarif, xlsx.")
    ] = "html,md,sarif,xlsx",
    analysis: Annotated[
        Path | None,
        typer.Option(
            exists=True,
            dir_okay=False,
            help="The analysis the findings came from, to write the annotated workbook.",
        ),
    ] = None,
) -> None:
    """Re-render the reports from a saved findings.json."""
    data = from_json(findings.read_text(encoding="utf-8"))
    wanted = [f for f in _parse_formats(formats) if f != "json"]
    source = InputFile.from_path(analysis) if analysis else None
    try:
        written = write_reports(data, out, wanted, source)
    except ValueError as exc:
        raise typer.BadParameter(str(exc), param_hint="--analysis") from exc
    _summary(data, written)


@app.command()
def ui(
    port: Annotated[
        int, typer.Option(help="Port on this computer (the next free one is used if taken).")
    ] = 8765,
    browser: Annotated[
        bool, typer.Option("--browser/--no-browser", help="Open the page in your web browser.")
    ] = True,
    pyodide_dir: Annotated[
        Path | None,
        typer.Option(
            exists=True,
            file_okay=False,
            help="A downloaded Pyodide release to use instead of loading it from its website "
            "(for computers without internet access).",
        ),
    ] = None,
    out: Annotated[
        Path | None,
        typer.Option(help="Only write the page into this folder (for hosting it), then exit."),
    ] = None,
) -> None:
    """Open the browser page: pick files and run the checks without the command line.

    The page is served from this computer only (127.0.0.1). The checks run inside the browser
    tab; your files are not uploaded anywhere. Stop with Ctrl+C.
    """
    import tempfile
    import webbrowser

    from csf_verify.web import PYODIDE_CDN, build_site, worker_csp
    from csf_verify.web.server import serve

    url_for_pyodide = "pyodide/" if pyodide_dir else PYODIDE_CDN
    if out is not None:
        build_site(out, url_for_pyodide)
        typer.echo(f"Wrote the page to {out}")
        return
    with tempfile.TemporaryDirectory(prefix="csf-verify-ui-") as tmp:
        site = build_site(Path(tmp), url_for_pyodide)
        server = serve(site, port, pyodide_dir, worker_csp(url_for_pyodide))
        url = f"http://127.0.0.1:{server.server_address[1]}/"
        typer.echo(f"csf-verify is running at {url}")
        typer.echo("Your files stay in the browser tab. Press Ctrl+C to stop.")
        if browser:
            webbrowser.open(url)
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            typer.echo("Stopped.")
        finally:
            server.server_close()


ai_app = typer.Typer(help="Optional AI-assisted checks.", no_args_is_help=True)
app.add_typer(ai_app, name="ai")


@ai_app.command("eval")
def ai_eval(
    ai_provider: Annotated[
        str | None, typer.Option(help="ollama (default), openai-compatible or anthropic.")
    ] = None,
    ai_model: Annotated[str | None, typer.Option(help="Model name.")] = None,
    ai_endpoint: Annotated[
        str | None, typer.Option(help="API address, if not the default.")
    ] = None,
    cases: Annotated[
        Path | None,
        typer.Option(exists=True, dir_okay=False, help="Labeled cases (YAML); default: built-in."),
    ] = None,
    sources: Annotated[
        Path | None,
        typer.Option(exists=True, file_okay=False, help="Folder of the cases' source files."),
    ] = None,
    out: Annotated[
        Path | None, typer.Option(dir_okay=False, help="Also write every answer to this JSON file.")
    ] = None,
) -> None:
    """Measure how often a model agrees with labeled cases (33 built-in, fictional)."""
    import json as _json

    from csf_verify.ai.evaluate import default_cases_path, load_cases, run_eval, summary_lines

    try:
        settings = settings_from(ai_provider, ai_model, ai_endpoint)
    except AIConfigError as exc:
        typer.echo(f"csf-verify: {exc}", err=True)
        raise typer.Exit(2) from None
    typer.echo(destination(settings), err=True)
    cases_path = cases or default_cases_path()
    loaded = load_cases(cases_path)
    sources_dir = sources or cases_path.parent.parent / "sources"

    def progress(i: int, n: int, r: object) -> None:
        typer.echo(f"\r  case {i} of {n}...", err=True, nl=False)

    try:
        result = run_eval(make_judge(settings), loaded, sources_dir, progress)
    except JudgeError as exc:
        typer.echo(f"\ncsf-verify: {exc}", err=True)
        raise typer.Exit(2) from None
    typer.echo("", err=True)
    for line in summary_lines(result):
        typer.echo(line)
    if out is not None:
        data = {
            "model": result.model,
            "provider": settings.provider,
            "agreement": round(result.agreement, 4),
            "cases": [
                {
                    "id": r.case.id,
                    "expected": r.case.expected,
                    "verdict": r.verdict,
                    "rationale": r.rationale,
                    "seconds": round(r.seconds, 2),
                }
                for r in result.results
            ],
        }
        out.write_text(_json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
        typer.echo(f"Wrote {out}")


@app.command()
def version() -> None:
    """Show the version."""
    typer.echo(f"csf-verify {__version__}")


@profiles_app.command("list")
def profiles_list() -> None:
    """List available profiles."""
    for pid in sorted(available_profiles()):
        p = load_profile(pid)
        typer.echo(f"{p.id}  {p.version}  {p.layer}  {p.title}  ({len(p.rules)} rules)")


@rules_app.command("explain")
def rules_explain(
    rule_id: Annotated[str, typer.Argument(help="Rule ID, e.g. sp1353-ipd.uc2.row-set")],
) -> None:
    """Show a rule, its parameters and its source."""
    for pid in sorted(available_profiles()):
        p = load_profile(pid)
        for r in p.rules:
            if r.id == rule_id:
                typer.echo(f"{r.id}: {r.title}")
                typer.echo(f"  Profile:  {p.id} {p.version} ({p.layer})")
                if r.layer and r.layer != p.layer:
                    typer.echo(f"  Layer:    {r.layer} (Extension, not NIST guidance)")
                typer.echo(f"  Severity: {r.severity}")
                typer.echo(f"  Check:    {r.check} {dict(r.params) if r.params else ''}")
                typer.echo(
                    f"  Source:   {r.source.document or p.source.document}, {r.source.locator}"
                )
                if r.source.quote:
                    typer.echo(f'  Quote:    "{r.source.quote}"')
                if r.notes:
                    typer.echo(f"  Notes:    {r.notes}")
                return
    typer.echo(f"Unknown rule {rule_id}", err=True)
    raise typer.Exit(2)


if __name__ == "__main__":  # pragma: no cover
    app()
