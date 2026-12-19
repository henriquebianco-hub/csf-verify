"""report.md: the reviewer report as Markdown, pasteable into tickets and wikis."""

from __future__ import annotations

from csf_verify.core import Core
from csf_verify.models import FindingsReport
from csf_verify.profiles import IDS_ONLY
from csf_verify.report.view import (
    DISCLAIMER,
    LAYER_LABEL,
    LAYERS,
    NOT_RUN_INTRO,
    QUALIFIED_REVIEW_QUOTE,
    QUALIFIED_REVIEW_SOURCE,
    SEVERITIES,
    SEVERITY_LABEL,
    SEVERITY_SYMBOL,
    build_view,
    not_run_text,
    rows_with_error,
    verdict,
)


def _cell(text: str) -> str:
    """Escape text for a Markdown table cell."""
    return (
        text.replace("\\", "\\\\")
        .replace("|", "\\|")
        .replace("<", "&lt;")
        .replace(">", "&gt;")
        .replace("\n", " ")
    )


def _quote(text: str) -> str:
    return "\n".join(f"> {_cell(line) or ' '}" for line in text.splitlines() or [""])


def render_markdown(report: FindingsReport, core: Core) -> str:
    view = build_view(report, core)
    run = report.run
    result = verdict(report)
    out: list[str] = ["# csf-verify review report", ""]
    for notice in run.notices:
        out += [f"> **Note:** {_cell(notice)}", ""]
    out += [
        f"> {QUALIFIED_REVIEW_QUOTE} ({QUALIFIED_REVIEW_SOURCE})",
        "",
        DISCLAIMER,
        "",
        "## Result",
        "",
        f"**{result.headline}**",
        "",
        *[f"{line}" for line in result.details],
        "",
        "## Summary",
        "",
        *(
            [f"- Identifier mentions checked: {run.analysis.rows_checked}"]
            if view.ids_only
            else [
                f"- Rows checked: {run.analysis.rows_checked} "
                f'(sheet "{_cell(run.analysis.sheet)}")',
                f"- Rows with an error: {rows_with_error(report)}",
            ]
        ),
        f"- Findings: {report.summary.total}",
    ]
    for sev in SEVERITIES:
        out.append(
            f"  - {SEVERITY_SYMBOL[sev]} {SEVERITY_LABEL[sev]}: {report.summary.by_severity[sev]}"
        )
    out.append("- By layer:")
    for layer in LAYERS:
        out.append(f"  - {LAYER_LABEL[layer]}: {report.summary.by_layer[layer]}")
    if run.not_run:
        out += ["", "## Checks not run", "", NOT_RUN_INTRO, ""]
        for item in run.not_run:
            title = report.rules[item.rule_id].title if item.rule_id in report.rules else ""
            out.append(f"- `{item.rule_id}` {_cell(title)}: {not_run_text(item)}")
    out += ["", "## Run", "", "| Item | Value |", "| --- | --- |"]
    out.append(f"| Tool | {run.tool} {run.tool_version} |")
    if run.use_case == IDS_ONLY:
        out.append("| Use case | None: CSF identifiers only |")
    else:
        out.append(f"| Use case | {run.use_case} ({run.prompt_variant} prompt) |")
    if run.analysis_variant:
        out.append(f"| Prompt variant | {_cell(run.analysis_variant)} (not the published prompt) |")
    for p in run.profiles:
        out.append(f"| Profile | {p.id} {p.version} ({LAYER_LABEL[p.layer]}) |")
    if run.ai is not None:
        limit = "; question limit reached" if run.ai.limit_reached else ""
        out.append(
            f"| AI model | {_cell(run.ai.model)} ({run.ai.provider}), prompt "
            f"{run.ai.prompt_version}: {run.ai.calls} asked, {run.ai.cached} cached{limit}; "
            "advisory |"
        )
    out.append(f"| CSF Core | {run.core.version}, SHA256 `{run.core.sha256}` |")
    for c in view.catalogs:
        out.append(f"| {c.name} Core | {c.version}, SHA256 `{c.sha256}` |")
    out += ["", "| Input | File | SHA256 |", "| --- | --- | --- |"]
    for i in run.inputs:
        out.append(f"| {i.role} | {_cell(i.name)} | `{i.sha256}` |")

    if view.ids_only:
        pass  # the summary already counts the identifier mentions
    elif view.document:  # a written report: Categories, not a table of Function rows
        out += ["", f"Categories checked: {run.analysis.rows_checked}"]
        if view.analysis_level:
            out += [f"Findings about the report as a whole: {view.analysis_level}"]
    else:
        out += [
            "",
            "## Findings by Function",
            "",
            "| Function | Rows | ✕ Errors | ! Warnings only | i Info only | No findings |",
            "| --- | --- | --- | --- | --- | --- |",
        ]
        for b in view.function_bars:
            out.append(
                f"| {b.code} {b.name} | {b.rows} | {b.errors} | {b.warnings} | {b.infos} "
                f"| {b.clean} |"
            )
    if view.analysis_level and not view.document:
        out += ["", f"Findings about the analysis as a whole (not one row): {view.analysis_level}"]

    out += ["", "## Findings", ""]
    if not view.findings:
        out.append("No findings.")
    else:
        out += [
            f"| # | Outcome | {view.cell_label} | Severity | Layer | Rule | Message |",
            "| --- | --- | --- | --- | --- | --- | --- |",
        ]
        for v in view.findings:
            out.append(
                f"| {v.number} | {_cell(v.outcome)} | {_cell(v.cell)} | {v.symbol} "
                f"{v.severity_label} | {v.layer_short} | `{v.f.rule_id}` | {_cell(v.f.message)} |"
            )
        out += ["", "## Finding details", ""]
        for v in view.findings:
            f = v.f
            loc = f.location
            out += [f"### {v.number}. {v.symbol} {v.severity_label}: {_cell(f.message)}", ""]
            out.append(f"- Finding ID: `{f.id}`")
            out.append(f"- Layer: {v.layer_label}")
            where = ", ".join(
                x
                for x in [
                    f'sheet "{_cell(loc.sheet)}"' if loc.sheet else "",
                    f"column {loc.column}" if loc.column else "",
                    f"row {loc.row}" if loc.row else "",
                ]
                if x
            )
            if v.document:
                where = _cell(v.place('"', '"'))
            out.append(f"- Location: {where or '—'}")
            if loc.outcome_id:
                text = f" — {_cell(v.outcome_text)}" if v.outcome_text else ""
                out.append(f"- Outcome: {_cell(loc.outcome_id)}{text}")
            out.append(f"- Rule: `{f.rule_id}` — {_cell(v.rule_title)}")
            src = f.rule_source
            out.append(f"- Source: {_cell(src.document)}, {_cell(src.locator)}")
            if src.quote:
                out.append(f'- Quote: "{_cell(src.quote)}"')
            if f.evidence:
                out += [f"- {view.text_label}:", "", _quote(f.evidence)]
            out.append("")
    out += ["---", "", f"*{QUALIFIED_REVIEW_QUOTE}* ({QUALIFIED_REVIEW_SOURCE}). {DISCLAIMER}", ""]
    return "\n".join(out)
