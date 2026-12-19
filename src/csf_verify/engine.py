"""Run a check: load inputs, run every enabled rule, and build the findings report.

Pure apart from reading the packaged Core and profiles: inputs arrive as bytes.
"""

from __future__ import annotations

import json
from collections import Counter
from collections.abc import Callable
from dataclasses import dataclass, field
from importlib import resources

from csf_verify import __version__
from csf_verify.ai.judge import PROMPT_VERSION, Judge
from csf_verify.checks import registry
from csf_verify.checks.context import CheckContext
from csf_verify.config import OrgConfig, load_org_config_bytes
from csf_verify.core import CSF, Core, load_catalog, load_core
from csf_verify.loaders import InputFile
from csf_verify.loaders.analysis import load_analysis
from csf_verify.loaders.document import load_document
from csf_verify.loaders.records import load_records
from csf_verify.loaders.register import load_register
from csf_verify.loaders.scan import load_scan
from csf_verify.loaders.sources import load_sources, unread_notices
from csf_verify.models import (
    FUNCTION_ORDER,
    SEVERITY_RANK,
    AIRunInfo,
    Analysis,
    AnalysisSummary,
    CoreRef,
    Counts,
    Finding,
    FindingsReport,
    InputRef,
    RuleInfo,
    RuleNotRun,
    RunInfo,
)
from csf_verify.profiles import (
    ALWAYS_ON,
    RunProfile,
    baseline_profile_id,
    resolve,
    with_citation_overrides,
)


@dataclass(frozen=True)
class RunInputs:
    analysis: InputFile
    use_case: str = "uc2"
    prompt_variant: str = "full"
    extra_profiles: list[str] = field(default_factory=list)
    register: InputFile | None = None
    sources: list[InputFile] | None = None
    records: list[InputFile] = field(default_factory=list)
    risk_register: InputFile | None = None
    community_profile: InputFile | None = None
    org_config: InputFile | None = None
    ai_register: InputFile | None = None
    assumptions: InputFile | None = None
    source_date_epoch: int | None = None
    # A model for the AI-assisted checks (``--ai``); None runs only the deterministic checks.
    judge: Judge | None = None
    ai_provider: str = ""


@dataclass(frozen=True)
class RunResult:
    report: FindingsReport
    analysis: Analysis
    profile: RunProfile


def _known_inputs() -> dict[str, str]:
    data = resources.files("csf_verify.report").joinpath("known_inputs.json").read_text("utf-8")
    raw: dict[str, dict[str, str]] = json.loads(data)
    return {sha: item["notice"] for sha, item in raw.items()}


SortKey = tuple[int, int, int, int, str, str, str]


def sort_key(core: Core, others: tuple[Core, ...] = ()) -> Callable[[Finding], SortKey]:
    """Findings in table order: by CSF Function, row, Core order. Outcomes of other catalogs
    (Privacy Framework rows) come after the six CSF Functions, in their catalog's order."""
    order = {oid: i for i, oid in enumerate(core.ids())}
    for other in others:
        for oid in other.ids():
            order.setdefault(oid, len(order))

    def key(f: Finding) -> SortKey:
        oid = f.location.outcome_id or ""
        fn = FUNCTION_ORDER.index(oid[:2]) if oid[:2] in FUNCTION_ORDER else -1
        if any(o.claims(oid) for o in others):
            fn = len(FUNCTION_ORDER)
        if not oid:
            fn = -1
        return (
            fn,
            f.location.row or 10**6,
            order.get(oid, len(order)),
            SEVERITY_RANK[f.severity],
            f.rule_id,
            f.location.column or "",
            f.id,
        )

    return key


def _unique(findings: list[Finding]) -> list[Finding]:
    seen: Counter[str] = Counter()
    out: list[Finding] = []
    for f in findings:
        seen[f.id] += 1
        if seen[f.id] > 1:  # identical rule + cell + discriminator: keep one
            continue
        out.append(f)
    return out


def _ai_info(inputs: RunInputs) -> AIRunInfo | None:
    judge = inputs.judge
    if judge is None:
        return None
    return AIRunInfo(
        provider=inputs.ai_provider or "custom",
        model=judge.model,
        prompt_version=PROMPT_VERSION,
        calls=int(getattr(judge, "calls", 0)),
        cached=int(getattr(judge, "hits", 0)),
        limit_reached=bool(getattr(judge, "limited", False)),
    )


SPLIT_BY_FUNCTION = "split-by-function"


def variant_notice(variant: str) -> str:
    """The report's note for an analysis made with a variant of the published prompt."""
    if variant == SPLIT_BY_FUNCTION:
        return (
            "This analysis was made with the prompt split by CSF Function: the same prompt and "
            "attachments were sent once per Function (GV, ID, PR, DE, RS, RC) and the answers "
            "merged. This is not NIST's method: SP 1353 gives one prompt for the whole answer. It "
            "is a variant for models whose context cannot hold the whole answer, not the single "
            "prompt as published. The checks are the same; compare its results with "
            "single-prompt runs with care."
        )
    return (
        f"The analysis workbook says it was made with a variant of the published prompt "
        f'("{variant}"), not the prompt as published. The checks are the same; compare its '
        f"results with runs of the published prompt with care."
    )


def catalogs_used(profile: RunProfile) -> tuple[Core, ...]:
    """The catalogs other than the CSF Core that the run's rules name in their params."""
    names: set[str] = set()
    for rule in profile.rules:
        params = rule.spec.params
        for key in ("catalog", "catalogs", "leave_to"):
            value = params.get(key)
            names.update([value] if isinstance(value, str) else value or [])
    return tuple(load_catalog(n) for n in sorted(names - {CSF}))


def ids_only_notice(found: int, also: tuple[Core, ...] = ()) -> str:
    """The report's note for a "CSF identifiers only" run. ``also``: other catalogs that some
    of the identifiers found belong to (the Privacy Framework 1.0 Core)."""
    if found == 0:
        return (
            "CSF identifiers only: no CSF outcome identifier was found in the file, so nothing "
            "was checked. A clean result here says nothing about the file."
        )
    mentions = (
        "1 mention of a CSF outcome identifier was"
        if found == 1
        else (f"{found} mentions of CSF outcome identifiers were")
    )
    return (
        f"CSF identifiers only: {mentions} found in the file and checked against the CSF 2.0 "
        f"Core{''.join(f' (and {c.name} identifiers against the {c.name} Core)' for c in also)}. "
        "Nothing else was checked: not ratings, citations or outcome text, and no SP 1353 "
        "prompt rules, because the file did not come from an SP 1353 prompt."
    )


def run(inputs: RunInputs) -> RunResult:
    core = load_core()
    org = load_org_config_bytes(inputs.org_config.data) if inputs.org_config else OrgConfig()
    profile_ids = [
        *ALWAYS_ON,
        baseline_profile_id(inputs.use_case, inputs.prompt_variant),
        *inputs.extra_profiles,
        *([f"ai-advisory.{inputs.use_case}"] if inputs.judge is not None else []),
    ]
    profile = resolve(profile_ids)
    others = catalogs_used(profile)
    if org.citations is not None:
        profile = with_citation_overrides(profile, org.citations.patterns)

    if profile.layout.format == "scan":
        analysis = load_scan(inputs.analysis, profile.layout)
    elif profile.layout.format == "document":
        analysis = load_document(inputs.analysis, profile.layout)
    else:
        analysis = load_analysis(
            inputs.analysis,
            profile.layout,
            profile.citations,
            register_file=inputs.ai_register,
            assumptions_file=inputs.assumptions,
        )
    sources = load_sources(inputs.sources) if inputs.sources is not None else None
    ctx = CheckContext(
        core=core,
        analysis=analysis,
        layout=profile.layout,
        citations=profile.citations,
        org=org,
        org_register=load_register(inputs.register) if inputs.register else None,
        sources=sources,
        records={f.stem: load_records(f) for f in inputs.records},
        risk_register=(
            load_records(
                inputs.risk_register,
                [*org.risk_register.id_columns, *org.risk_register.status_columns],
            )
            if inputs.risk_register
            else None
        ),
        community_profile=inputs.community_profile,
        judge=inputs.judge,
    )

    findings: list[Finding] = []
    not_run: list[RuleNotRun] = []
    for rule in profile.rules:
        fn, _ = registry.get(rule.spec.check)
        rule_ctx, params = ctx.for_rule(rule), dict(rule.spec.params)
        findings.extend(fn(rule_ctx, params))
        missing = registry.missing_inputs(rule.spec.check, rule_ctx, params)
        if missing:
            not_run.append(
                RuleNotRun(
                    rule_id=rule.spec.id,
                    missing=[m.input for m in missing],
                    partial=all(m.partial for m in missing),
                )
            )
    findings = _unique(sorted(findings, key=sort_key(core, others)))

    files: list[tuple[str, InputFile]] = [("analysis", inputs.analysis)]
    for role, f in (
        ("source-register", inputs.register),
        ("risk-register", inputs.risk_register),
        ("community-profile", inputs.community_profile),
        ("org-config", inputs.org_config),
        ("ai-register", inputs.ai_register),
        ("assumptions", inputs.assumptions),
    ):
        if f is not None:
            files.append((role, f))
    files += [("records", f) for f in inputs.records]
    files += [("source", f) for f in inputs.sources or []]
    input_refs = sorted(
        (InputRef(role=r, name=f.name, sha256=f.sha256) for r, f in files),
        key=lambda i: (i.role != "analysis", i.role, i.name),
    )
    known = _known_inputs()
    notices = sorted({known[i.sha256] for i in input_refs if i.sha256 in known})
    notices += unread_notices(inputs.sources or [], sources or [])
    if analysis.variant:
        notices.insert(0, variant_notice(analysis.variant))
    if profile.layout.format == "scan":
        also = tuple(c for c in others if any(c.claims(r.outcome_id) for r in analysis.rows))
        notices.insert(0, ids_only_notice(len(analysis.rows), also))

    by_sev = Counter(f.severity for f in findings)
    by_layer = Counter(f.layer for f in findings)
    report = FindingsReport(
        run=RunInfo(
            tool_version=__version__,
            use_case=profile.use_case,
            prompt_variant=profile.prompt_variant,
            profiles=[p.ref() for p in profile.profiles],
            core=CoreRef(version=core.version, sha256=core.sha256, source=core.source),
            catalogs=[CoreRef(version=c.version, sha256=c.sha256, source=c.source) for c in others],
            inputs=input_refs,
            analysis=AnalysisSummary(
                sheet=analysis.sheet,
                rows_checked=len(analysis.rows),
                outcome_ids=[r.outcome_id for r in analysis.rows],
                format=analysis.format,
            ),
            notices=notices,
            not_run=sorted(not_run, key=lambda r: r.rule_id),
            source_date_epoch=inputs.source_date_epoch,
            ai=_ai_info(inputs),
            analysis_variant=analysis.variant,
        ),
        summary=Counts(
            by_severity={s: by_sev.get(s, 0) for s in ("error", "warning", "info")},
            by_layer={k: by_layer.get(k, 0) for k in ("baseline", "extension", "ai-advisory")},
            total=len(findings),
        ),
        rules={
            r.spec.id: RuleInfo(
                title=r.spec.title,
                check=r.spec.check,
                profile=r.profile_id,
                severity=r.spec.severity,
                layer=r.layer,
                notes=r.spec.notes,
                source=r.source,
            )
            for r in sorted(profile.rules, key=lambda r: r.spec.id)
        },
        findings=findings,
    )
    return RunResult(report=report, analysis=analysis, profile=profile)
