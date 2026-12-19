"""Presentation model shared by the Markdown and HTML reports: labels, groupings and chart data,
derived from a FindingsReport and the Core. Pure functions only."""

from __future__ import annotations

from collections import Counter, defaultdict
from dataclasses import dataclass, field

from csf_verify.core import CATALOGS, CSF, Core, level_of, load_catalog
from csf_verify.models import (
    FUNCTION_ORDER,
    SEVERITY_RANK,
    Finding,
    FindingsReport,
    Location,
    RuleInfo,
    RuleNotRun,
)
from csf_verify.profiles import IDS_ONLY

SEVERITIES = ("error", "warning", "info")
SEVERITY_SYMBOL = {"error": "✕", "warning": "!", "info": "i"}
SEVERITY_LABEL = {"error": "Error", "warning": "Warning", "info": "Info"}
LAYERS = ("baseline", "extension", "ai-advisory")
LAYER_LABEL = {
    "baseline": "Baseline (NIST as written)",
    "extension": "Extension, not NIST guidance",
    "ai-advisory": "AI-assisted, advisory",
}
LAYER_SHORT = {"baseline": "Baseline", "extension": "Extension", "ai-advisory": "AI advisory"}
QUALIFIED_REVIEW_QUOTE = "AI-generated content should always be reviewed by qualified personnel."
QUALIFIED_REVIEW_SOURCE = "NIST SP 1353 (Initial Public Draft), pp. 3 and 7"
DISCLAIMER = (
    "This report lists findings against the rules named in each finding. It is an aid to the "
    "human reviewer, not a compliance determination."
)
ANALYSIS_LEVEL = "Analysis"
# Columns of a written report's per-category rows (see loaders/document.py).
DOCUMENT_COLUMNS = {"S": "Status", "E": "Evidence", "B": "Category"}
# A text line or Word paragraph of a "CSF identifiers only" run (loaders/scan.py).
SCAN_TEXT_COLUMN = "text"


def _doc_parts(loc: Location, doc_format: str) -> list[str]:
    """Part and position of a finding in a written document."""
    if loc.column == SCAN_TEXT_COLUMN:
        unit = "line" if doc_format == "markdown" else "paragraph"
        return [f"{unit} {loc.row}" if loc.row else ""]
    return [
        DOCUMENT_COLUMNS.get(loc.column, loc.column) if loc.column else "",
        f"line {loc.row}" if loc.row and doc_format == "markdown" else "",
    ]


@dataclass(frozen=True)
class FindingView:
    f: Finding
    number: int
    function: str
    function_name: str
    category: str
    outcome_text: str
    rule: RuleInfo | None
    anchor: str
    doc_format: str = "workbook"
    catalog: str = ""  # the catalog the outcome ID belongs to, as messages name it ("CSF 2.0")

    @property
    def document(self) -> bool:
        return self.doc_format != "workbook"

    def place(self, open_q: str = "“", close_q: str = "”") -> str:
        """Where a finding in a written report is: section, part and (Markdown) line."""
        loc = self.f.location
        parts = [
            f"Section {open_q}{loc.sheet}{close_q}" if loc.sheet else "",
            *_doc_parts(loc, self.doc_format),
        ]
        return ", ".join(p for p in parts if p) or "Whole analysis"

    @property
    def severity_label(self) -> str:
        return SEVERITY_LABEL[self.f.severity]

    @property
    def symbol(self) -> str:
        return SEVERITY_SYMBOL[self.f.severity]

    @property
    def layer_label(self) -> str:
        return LAYER_LABEL[self.f.layer]

    @property
    def layer_short(self) -> str:
        return LAYER_SHORT[self.f.layer]

    @property
    def rule_title(self) -> str:
        return self.rule.title if self.rule else self.f.rule_id

    @property
    def cell(self) -> str:
        loc = self.f.location
        if self.document:
            parts = _doc_parts(loc, self.doc_format)
            return ", ".join(p for p in parts if p) or "—"
        if loc.cell:
            return loc.cell
        if loc.row:
            return f"row {loc.row}"
        return "—"

    @property
    def outcome(self) -> str:
        return self.f.location.outcome_id or "—"

    @property
    def sort_rank(self) -> int:
        return SEVERITY_RANK[self.f.severity]


@dataclass(frozen=True)
class FunctionBar:
    code: str
    name: str
    rows: int
    errors: int
    warnings: int
    infos: int
    clean: int
    findings: int


@dataclass(frozen=True)
class MapCell:
    outcome_id: str
    label: str
    worst: str | None
    count: int
    missing: bool = False


@dataclass(frozen=True)
class MapGroup:
    category: str
    function: str
    cells: list[MapCell]


@dataclass(frozen=True)
class RuleBar:
    rule_id: str
    title: str
    count: int
    severity: str


@dataclass(frozen=True)
class ReportView:
    report: FindingsReport
    findings: list[FindingView]
    function_bars: list[FunctionBar]
    map_groups: list[MapGroup]
    rule_bars: list[RuleBar]
    functions: list[tuple[str, str]]
    categories: list[str]
    rules: list[tuple[str, str]]
    analysis_level: int
    layer_counts: dict[str, int] = field(default_factory=dict)
    catalogs: list[Core] = field(default_factory=list)  # other catalogs, from run.catalogs

    @property
    def document(self) -> bool:
        return self.report.run.analysis.format != "workbook"

    @property
    def ids_only(self) -> bool:
        return self.report.run.use_case == IDS_ONLY

    @property
    def cell_label(self) -> str:
        return "Where" if self.document else "Cell"

    @property
    def text_label(self) -> str:
        return "Text" if self.document else "Cell text"

    @property
    def table_label(self) -> str:
        return "Evaluation" if self.document else "Table"

    @property
    def table_value(self) -> str:
        kind = "Section" if self.document else "Sheet"
        return f"{kind} “{self.report.run.analysis.sheet}”"


NOT_RUN_INTRO = (
    "These rules needed an input that was not given, so they did not run, or ran only in part. "
    "No finding from them does not mean they passed."
)


def not_run_text(item: RuleNotRun) -> str:
    """One line saying what a rule needed: 'Did not run: needs --risk-register.'"""
    state = "Ran in part" if item.partial else "Did not run"
    return f"{state}: needs {' and '.join(item.missing)}."


@dataclass(frozen=True)
class Verdict:
    """The one-line answer at the top of the report: can the reviewer rely on this analysis yet?

    Only baseline and extension findings decide it, as they decide the exit status; AI-assisted
    findings are advisory. It never says the analysis or the organization is compliant."""

    kind: str  # "error", "warning" or "clean"
    headline: str
    details: tuple[str, ...]


def _n(count: int, word: str) -> str:
    return f"{count} {word}{'' if count == 1 else 's'}"


def verdict(report: FindingsReport) -> Verdict:
    decided = [f for f in report.findings if f.layer != "ai-advisory"]
    errors = [f for f in decided if f.severity == "error"]
    warnings = sum(1 for f in decided if f.severity == "warning")
    document = report.run.analysis.format != "workbook"
    ids_only = report.run.use_case == IDS_ONLY
    unit = "identifier mention" if ids_only else "Category" if document else "row"
    units = "identifier mentions" if ids_only else "Categories" if document else "rows"
    details: list[str] = []
    if errors:
        kind = "error"
        headline = f"Do not rely on this analysis yet: {_n(len(errors), 'error')} to resolve."
        with_error = len({f.location.outcome_id for f in errors if f.location.outcome_id})
        if ids_only:  # each finding is one mention of an identifier
            with_error = len(errors)
        if with_error:
            details.append(
                f"{with_error} of {report.run.analysis.rows_checked} {units} checked have an "
                "error. Start with the errors, then read the warnings."
            )
        else:
            details.append("Start with the errors, then read the warnings.")
    elif warnings:
        kind = "warning"
        headline = f"No errors. {_n(warnings, 'warning')} for the reviewer to look at."
        details.append(
            "A warning can be a real problem or an acceptable choice. Each one names its rule "
            "and the NIST text the rule comes from."
        )
    else:
        kind = "clean"
        headline = "No errors or warnings from the checks that ran."
        if ids_only and report.run.analysis.rows_checked == 0:
            headline = "Nothing was checked: no CSF outcome identifier was found in the file."
        details.append(
            f"This does not show that every {unit} is right, and it is not a compliance "
            "determination. A qualified reviewer still reads the analysis."
        )
    if report.run.not_run:
        details.append(
            f"{_n(len(report.run.not_run), 'check')} did not run, or ran only in part, because "
            "an input was missing. See “Checks not run”."
        )
    advisory = report.summary.by_layer.get("ai-advisory", 0)
    if advisory:
        details.append(
            f"{_n(advisory, 'AI-assisted finding')} "
            + ("is advisory and does not" if advisory == 1 else "are advisory and do not")
            + " change this result."
        )
    return Verdict(kind=kind, headline=headline, details=tuple(details))


def rows_with_error(report: FindingsReport) -> int:
    """Rows (or Categories) with at least one baseline or extension error."""
    return len(
        {
            f.location.outcome_id
            for f in report.findings
            if f.severity == "error" and f.layer != "ai-advisory" and f.location.outcome_id
        }
    )


def _worst(severities: list[str]) -> str | None:
    return min(severities, key=lambda s: SEVERITY_RANK[s]) if severities else None


def run_catalogs(report: FindingsReport) -> list[Core]:
    """The catalogs other than the CSF Core that the run checked against (``run.catalogs``),
    matched to the packaged snapshots by SHA256."""
    used = {c.sha256 for c in report.run.catalogs}
    others = (load_catalog(name) for name in CATALOGS if name != CSF)
    return [c for c in others if c.sha256 in used]


def build_view(report: FindingsReport, core: Core) -> ReportView:
    names = {e.id: e.name for e in core.elements if e.level == "function"}
    others = run_catalogs(report)
    views: list[FindingView] = []
    for n, f in enumerate(report.findings, start=1):
        oid = f.location.outcome_id or ""
        fn = oid[:2] if oid[:2] in FUNCTION_ORDER else ""
        fn_name = names.get(fn, "Whole analysis" if not oid else "Unknown")
        catalog = next((c for c in others if c.claims(oid)), core)
        if catalog is not core:
            # Outcomes of another catalog (Privacy Framework rows) form their own group.
            fn, fn_name = catalog.name, "outcomes"
        element = catalog.get(oid)
        views.append(
            FindingView(
                f=f,
                number=n,
                function=fn or ANALYSIS_LEVEL,
                function_name=fn_name,
                category=oid[:5] if level_of(oid) in ("category", "subcategory") else "",
                outcome_text=element.text if element else "",
                rule=report.rules.get(f.rule_id),
                anchor=f"finding-{f.id}",
                doc_format=report.run.analysis.format,
                catalog=catalog.name,
            )
        )

    by_outcome: dict[str, list[str]] = defaultdict(list)
    for f in report.findings:
        if f.location.outcome_id:
            by_outcome[f.location.outcome_id].append(f.severity)

    subcategory_rows = [
        oid for oid in report.run.analysis.outcome_ids if level_of(oid) == "subcategory"
    ]
    bars: list[FunctionBar] = []
    for fn in FUNCTION_ORDER:
        rows = [oid for oid in subcategory_rows if oid.startswith(fn)]
        worst = [_worst(by_outcome.get(oid, [])) for oid in rows]
        bars.append(
            FunctionBar(
                code=fn,
                name=names.get(fn, fn),
                rows=len(rows),
                errors=worst.count("error"),
                warnings=worst.count("warning"),
                infos=worst.count("info"),
                clean=worst.count(None),
                findings=sum(len(by_outcome.get(oid, [])) for oid in set(rows)),
            )
        )

    present = set(subcategory_rows)
    missing = [
        oid
        for oid in core.ids("subcategory")
        if oid in by_outcome and oid not in present and level_of(oid) == "subcategory"
    ]
    groups: dict[str, list[MapCell]] = defaultdict(list)
    order: list[str] = []
    core_order = {oid: i for i, oid in enumerate(core.ids())}
    cells = [(oid, False) for oid in subcategory_rows] + [(oid, True) for oid in missing]
    # Missing outcomes slot in at their Core position so the map reads in Core order.
    cells.sort(key=lambda t: (core_order.get(t[0][:5], 10**6), core_order.get(t[0], 10**6)))
    for oid, is_missing in cells:
        cat = oid[:5]
        if cat not in groups:
            order.append(cat)
        sev = by_outcome.get(oid, [])
        groups[cat].append(
            MapCell(
                outcome_id=oid,
                label=oid[6:] if len(oid) > 6 else oid,
                worst=_worst(sev),
                count=len(sev),
                missing=is_missing,
            )
        )
    map_groups = [MapGroup(category=c, function=c[:2], cells=groups[c]) for c in order]

    rule_counts = Counter(f.rule_id for f in report.findings)
    rule_bars = [
        RuleBar(
            rule_id=rid,
            title=report.rules[rid].title if rid in report.rules else rid,
            count=count,
            severity=report.rules[rid].severity if rid in report.rules else "info",
        )
        for rid, count in sorted(rule_counts.items(), key=lambda t: (-t[1], t[0]))
    ][:10]

    functions = [(fn, names.get(fn, fn)) for fn in FUNCTION_ORDER]
    if any(v.function == ANALYSIS_LEVEL for v in views):
        functions = [(ANALYSIS_LEVEL, "Whole analysis"), *functions]
    functions += [(c.name, "outcomes") for c in others if any(v.function == c.name for v in views)]
    categories = sorted(
        {v.category for v in views if v.category}, key=lambda c: core_order.get(c, 10**6)
    )
    rules = sorted({(v.f.rule_id, v.rule_title) for v in views})
    return ReportView(
        report=report,
        findings=views,
        function_bars=bars,
        map_groups=map_groups,
        rule_bars=rule_bars,
        functions=functions,
        categories=categories,
        rules=rules,
        analysis_level=sum(1 for v in views if v.function == ANALYSIS_LEVEL),
        layer_counts=dict(report.summary.by_layer),
        catalogs=others,
    )
