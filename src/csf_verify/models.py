"""Typed models shared by loaders, checks and reporters."""

from __future__ import annotations

import hashlib
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field

Severity = Literal["error", "warning", "info"]
AnalysisFormat = Literal["workbook", "docx", "markdown"]
Layer = Literal["baseline", "extension", "ai-advisory"]

SEVERITY_RANK: dict[str, int] = {"error": 0, "warning": 1, "info": 2}
FUNCTION_ORDER: tuple[str, ...] = ("GV", "ID", "PR", "DE", "RS", "RC")


class _Frozen(BaseModel):
    model_config = ConfigDict(frozen=True, extra="forbid")


class Row(_Frozen):
    """One outcome row of the analysis table."""

    outcome_id: str
    outcome_text: str = ""
    sheet: str
    row: int
    cells: dict[str, str] = Field(default_factory=dict)

    def cell(self, column: str) -> str:
        return self.cells.get(column, "")


class RegisterEntry(_Frozen):
    """One entry of a source register (the AI's part 1, or the organization's own list)."""

    id: str
    title: str = ""
    path: str = ""
    type: str = ""
    row: int | None = None


class AssumptionEntry(_Frozen):
    outcome_id: str
    text: str = ""
    row: int | None = None


class Section(_Frozen):
    """A part of the analysis outside the main table (for example the source register sheet)."""

    name: str
    sheet: str
    present: bool
    text: str = ""  # the sheet's cells, one line per row, cells joined by " | "


class Analysis(_Frozen):
    name: str
    sha256: str
    sheet: str
    rows: list[Row]
    source_register: list[RegisterEntry] | None = None
    source_register_sheet: str | None = None
    assumptions: list[AssumptionEntry] | None = None
    assumptions_sheet: str | None = None
    sections: dict[str, Section] = Field(default_factory=dict)
    # "docx" or "markdown" for a written report (Use Case 1). Its rows are the report's
    # per-category subsections; ``row`` is the paragraph (docx) or line (markdown) number.
    format: AnalysisFormat = "workbook"
    matrix: list[Row] | None = None  # rows of a summary status table, when the report has one
    matrix_sheet: str | None = None
    # Set when the workbook says it came from a variant of the published prompt (its
    # "Prompt variant" sheet), such as "split-by-function".
    variant: str | None = None


class Citation(_Frozen):
    raw: str
    kind: str
    target_id: str
    locator: str = ""
    column: str
    row: int
    # False for a key the analysis defined in its own register outside the citation patterns.
    in_scheme: bool = True


class Source(_Frozen):
    id: str
    title: str = ""
    path: str
    text: str = ""


class Record(_Frozen):
    """A system-of-record row: declared fields as text."""

    set: str
    fields: dict[str, str]
    row: int


class Location(_Frozen):
    sheet: str | None = None
    row: int | None = None
    column: str | None = None
    outcome_id: str | None = None

    @property
    def cell(self) -> str | None:
        if self.column and self.row:
            return f"{self.column}{self.row}"
        return None


class RuleSource(_Frozen):
    document: str
    locator: str = ""
    quote: str = ""
    url: str = ""


class Finding(_Frozen):
    id: str
    rule_id: str
    severity: Severity
    layer: Layer
    location: Location
    message: str
    evidence: str = ""
    rule_source: RuleSource


def finding_id(rule_id: str, location: Location, discriminator: str = "") -> str:
    """Stable ID: first 12 hex digits of SHA256 over rule, sheet, cell and outcome.

    ``discriminator`` separates two findings of one rule on the same cell (for example two
    unresolved citation IDs in one cell). It is empty in the common case.
    """
    parts = [
        rule_id,
        location.sheet or "",
        location.cell or "",
        location.outcome_id or "",
        discriminator,
    ]
    return hashlib.sha256("\x1f".join(parts).encode("utf-8")).hexdigest()[:12]


# --- report models (serialized to findings.json) -------------------------------------------


class ProfileRef(_Frozen):
    id: str
    version: str
    layer: Layer
    title: str = ""


class CoreRef(_Frozen):
    version: str
    sha256: str
    source: str


class InputRef(_Frozen):
    role: str
    name: str
    sha256: str


class AnalysisSummary(_Frozen):
    sheet: str
    rows_checked: int
    outcome_ids: list[str]
    format: AnalysisFormat = "workbook"


class RuleNotRun(_Frozen):
    """A rule that did not run, or ran only in part, because an input it needs was not given."""

    rule_id: str
    missing: list[str]
    partial: bool = False


class AIRunInfo(_Frozen):
    """The model behind the run's AI-assisted findings (``--ai``). No endpoint or key."""

    provider: str
    model: str
    prompt_version: str
    calls: int  # questions sent to the model in this run
    cached: int  # answers taken from the cache
    limit_reached: bool = False


class RunInfo(_Frozen):
    tool: str = "csf-verify"
    tool_version: str
    use_case: str
    prompt_variant: str
    profiles: list[ProfileRef]
    core: CoreRef
    # Other catalogs the run's rules check outcomes against (the Privacy Framework 1.0 Core).
    catalogs: list[CoreRef] = Field(default_factory=list)
    inputs: list[InputRef]
    analysis: AnalysisSummary
    notices: list[str] = Field(default_factory=list)
    not_run: list[RuleNotRun] = Field(default_factory=list)
    source_date_epoch: int | None = None
    ai: AIRunInfo | None = None
    # The variant of the published prompt the analysis says it came from ("split-by-function"),
    # or None for the prompt as published. Read from the workbook; it changes no check.
    analysis_variant: str | None = None


class Counts(_Frozen):
    by_severity: dict[str, int]
    by_layer: dict[str, int]
    total: int


class RuleInfo(_Frozen):
    """What a report needs to explain a rule without loading its profile."""

    title: str
    check: str
    profile: str
    severity: Severity
    layer: Layer
    notes: str = ""
    source: RuleSource


class FindingsReport(_Frozen):
    schema_version: str = "0.1"
    run: RunInfo
    summary: Counts
    rules: dict[str, RuleInfo]
    findings: list[Finding]
