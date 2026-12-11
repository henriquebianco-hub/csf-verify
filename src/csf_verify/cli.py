"""Command line interface."""

from __future__ import annotations

import os
from pathlib import Path
from typing import Annotated

import typer
import yaml

from csf_verify import __version__
from csf_verify.engine import RunInputs, RunResult, run
from csf_verify.examples import (
    DEMO_USE_CASES,
    demo_inputs,
    files_in,
)
from csf_verify.loaders import InputFile
from csf_verify.models import SEVERITY_RANK, FindingsReport
from csf_verify.outputs import FORMATS, render_outputs
from csf_verify.profiles import available_profiles, load_profile
from csf_verify.report.json import from_json

app = typer.Typer(
    help="Check AI-generated NIST CSF 2.0 analyses against NIST SP 1353 rules, the CSF 2.0 Core "
    "and your own records.",
    no_args_is_help=True,
    add_completion=False,
)
profiles_app = typer.Typer(help="List profiles.", no_args_is_help=True)
rules_app = typer.Typer(help="Explain rules.", no_args_is_help=True)
app.add_typer(profiles_app, name="profiles")
app.add_typer(rules_app, name="rules")

USE_CASES = ("uc1", "uc2", "uc3")
PROMPT_VARIANTS = ("full", "abbreviated")
TROUBLESHOOTING = "docs/guide/troubleshooting.md"


def _run_or_explain(inputs: RunInputs) -> RunResult:
    """Run the checks; turn a problem with the inputs into one clear line and exit status 2."""
    try:
        return run(inputs)
    except (ValueError, yaml.YAMLError) as exc:
        lines = [line.rstrip() for line in str(exc).strip().splitlines()] or [type(exc).__name__]
        typer.echo(f"csf-verify could not check {inputs.analysis.name}: {lines[0]}", err=True)
        for line in lines[1:8]:  # YAML and config errors explain themselves over a few lines
            typer.echo(f"  {line}", err=True)
        typer.echo(f"See {TROUBLESHOOTING} for common causes and fixes.", err=True)
        raise typer.Exit(2) from None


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
    return 1 if any(SEVERITY_RANK[f.severity] <= limit for f in report.findings) else 0


def _summary(report: FindingsReport, written: list[Path]) -> None:
    s = report.summary
    typer.echo(
        f"Checked {report.run.analysis.rows_checked} rows: {s.total} findings "
        f"({s.by_severity['error']} errors, {s.by_severity['warning']} warnings, "
        f"{s.by_severity['info']} info)."
    )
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
    use_case: Annotated[str, typer.Option(help="SP 1353 use case: uc1, uc2 or uc3.")] = "uc2",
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
    inputs = RunInputs(
        analysis=InputFile.from_path(analysis),
        use_case=use_case,
        prompt_variant=prompt_variant,
        extra_profiles=list(profile or []),
        register=InputFile.from_path(register) if register else None,
        sources=[f for p in sources for f in _files_or_folder(p)] if sources else None,
        records=[InputFile.from_path(p) for p in records or []],
        risk_register=InputFile.from_path(risk_register) if risk_register else None,
        org_config=InputFile.from_path(org_config) if org_config else None,
        ai_register=InputFile.from_path(ai_register) if ai_register else None,
        assumptions=InputFile.from_path(assumptions) if assumptions else None,
        source_date_epoch=_source_date_epoch(),
    )
    result = _run_or_explain(inputs)
    written = write_reports(result.report, out, _parse_formats(formats), inputs.analysis)
    _summary(result.report, written)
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
) -> None:
    """Run on the built-in device lifecycle example (fictional data with planted mistakes)."""
    if use_case not in DEMO_USE_CASES:
        raise typer.BadParameter(f"use {' or '.join(DEMO_USE_CASES)}", param_hint="--use-case")
    inputs = demo_inputs(_source_date_epoch(), use_case)
    result = run(inputs)
    written = write_reports(result.report, out, list(FORMATS), inputs.analysis)
    _summary(result.report, written)
    typer.echo("This is a demo on fictional data; the findings are expected.")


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
