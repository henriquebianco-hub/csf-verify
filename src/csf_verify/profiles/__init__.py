"""Profile loading, validation and merging.

A profile is a YAML file under ``profiles/``. Rules are check types plus parameters; every rule
cites its source. The run profile is the always-on ``csf-2.0`` and ``privacy-framework-1.0``
profiles followed by the selected use-case profile and any extension profiles, merged in that
order.
"""

from __future__ import annotations

import datetime as dt
import re
from functools import cache
from importlib import resources
from pathlib import Path
from typing import Any, Literal

import yaml
from pydantic import BaseModel, ConfigDict, Field, field_validator

from csf_verify.models import Layer, ProfileRef, RuleSource, Severity
from csf_verify.regex_safety import problem as regex_problem


class _Strict(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)


class SourceSpec(_Strict):
    """Where a rule comes from, relative to its profile's source document."""

    locator: str
    quote: str = ""
    document: str | None = None


class RuleSpec(_Strict):
    id: str
    title: str
    check: str
    params: dict[str, Any] = Field(default_factory=dict)
    severity: Severity
    source: SourceSpec
    notes: str = ""
    # A rule whose method is csf-verify's or the organization's, not the prompt's, may sit in
    # a baseline profile but carries ``layer: extension`` so reports label it as such.
    layer: Layer | None = None

    @field_validator("id")
    @classmethod
    def _id_format(cls, v: str) -> str:
        if not re.fullmatch(r"[a-z0-9.\-]+\.[a-z0-9\-]+", v):
            raise ValueError(f"rule id {v!r} must look like <profile>.<usecase>.<slug>")
        return v


class ProfileSource(_Strict):
    document: str
    file: str = ""
    date: dt.date | None = None
    url: str = ""
    sha256: str = ""
    file_sha256: str = ""


class SheetSpec(_Strict):
    names: list[str]


class LayoutSpec(_Strict):
    template: str
    sheet: str
    header_row: int = 1
    outcome_id_column: str = "A"
    outcome_text_column: str = "B"
    columns: dict[str, str] = Field(default_factory=dict)
    source_register: SheetSpec | None = None
    assumptions: SheetSpec | None = None
    verification: SheetSpec | None = None
    # A written report (Use Case 1) instead of a workbook. ``sheet`` then names the section
    # holding the per-category subsections, ``sections`` the report's headings and ``matrix``
    # the section holding the summary status table.
    format: Literal["workbook", "document", "scan"] = "workbook"
    sections: dict[str, SheetSpec] = Field(default_factory=dict)
    matrix: str | None = None
    status_label: str = "Status"
    # ``format: scan`` ("CSF identifiers only"): the regular expression that finds outcome
    # identifiers anywhere in a file. Every match becomes one row of the analysis.
    scan_pattern: str = ""

    @field_validator("scan_pattern")
    @classmethod
    def _scan_pattern_compiles(cls, v: str) -> str:
        if not v:
            return v
        issue = regex_problem(v)
        if issue is not None:
            raise ValueError(f"scan_pattern {issue}")
        try:
            re.compile(v)
        except re.error as exc:
            raise ValueError(f"scan_pattern is not a valid regular expression: {exc}") from exc
        return v


class RegisterKeysSpec(_Strict):
    """Citation keys an analysis defines in its own source register outside ``patterns`` (a
    bare "SPEC" or "RR"). Each counts as a citation where it appears in brackets. Its kind is
    the first kind in ``kind_words`` with a word that the register entry's text contains (for
    example "interview"), else ``other_kind``."""

    kind_words: dict[str, list[str]] = Field(default_factory=dict)
    other_kind: str = "other"


class CitationsSpec(_Strict):
    patterns: dict[str, str] = Field(default_factory=dict)
    register_keys: RegisterKeysSpec | None = None

    @field_validator("patterns")
    @classmethod
    def _patterns_compile(cls, v: dict[str, str]) -> dict[str, str]:
        for kind, pattern in v.items():
            issue = regex_problem(pattern)
            if issue is not None:
                raise ValueError(f"citation pattern {kind!r} {issue}")
            try:
                rx = re.compile(pattern)
            except re.error as exc:
                raise ValueError(
                    f"citation pattern {kind!r} is not a valid regular expression: {exc}"
                ) from exc
            if "id" not in rx.groupindex:
                raise ValueError(f"citation pattern {kind!r} needs a named group 'id'")
        return v


class Profile(_Strict):
    id: str
    version: str
    title: str
    layer: Layer
    use_case: str | None = None
    prompt_variant: str | None = None
    extends: list[str] = Field(default_factory=list)
    source: ProfileSource
    layout: LayoutSpec | None = None
    citations: CitationsSpec | None = None
    rules: list[RuleSpec] = Field(default_factory=list)
    disable: list[str] = Field(default_factory=list)

    def ref(self) -> ProfileRef:
        return ProfileRef(id=self.id, version=self.version, layer=self.layer, title=self.title)


class ResolvedRule(_Strict):
    """A rule with its source and layer resolved from its profile."""

    spec: RuleSpec
    profile_id: str
    layer: Layer
    source: RuleSource


class RunProfile(_Strict):
    profiles: list[Profile]
    layout: LayoutSpec
    citations: CitationsSpec
    rules: list[ResolvedRule]
    use_case: str
    prompt_variant: str


class ProfileError(ValueError):
    pass


def profiles_root() -> Path:
    """Installed wheels carry profiles under csf_verify/_data; a checkout uses ./profiles."""
    packaged = Path(str(resources.files("csf_verify"))) / "_data" / "profiles"
    if packaged.is_dir():
        return packaged
    return Path(__file__).resolve().parents[3] / "profiles"


def load_profile_text(text: str) -> Profile:
    raw = yaml.safe_load(text)
    return Profile.model_validate(raw)


@cache
def available_profiles() -> dict[str, Path]:
    found: dict[str, Path] = {}
    for path in sorted(profiles_root().rglob("*.yaml")):
        raw = yaml.safe_load(path.read_text(encoding="utf-8"))
        if isinstance(raw, dict) and "id" in raw:
            found[str(raw["id"])] = path
    return found


def load_profile(profile_id: str) -> Profile:
    paths = available_profiles()
    if profile_id not in paths:
        known = ", ".join(sorted(paths))
        raise ProfileError(f"unknown profile {profile_id!r}; available: {known}")
    return load_profile_text(paths[profile_id].read_text(encoding="utf-8"))


IDS_ONLY = "ids"
# Profiles every run starts with: the CSF 2.0 Core checks, and the Privacy Framework 1.0 Core
# checks for Privacy Framework outcomes a profile selects.
ALWAYS_ON: tuple[str, ...] = ("csf-2.0", "privacy-framework-1.0")


def baseline_profile_id(use_case: str, prompt_variant: str = "full") -> str:
    if use_case == IDS_ONLY:  # CSF identifiers only: no prompt, so no prompt variant
        return "csf-ids.any"
    family = "sp1353-ipd" if prompt_variant == "full" else "sp1353-ipd-abbreviated"
    return f"{family}.{use_case}"


def resolve(profile_ids: list[str]) -> RunProfile:
    """Merge profiles in order. Later profiles add rules, replace rules with the same ID, or
    disable rules by ID. Exactly one profile must define the table layout."""
    profiles = [load_profile(pid) for pid in profile_ids]
    return merge(profiles)


def merge(profiles: list[Profile]) -> RunProfile:
    layout: LayoutSpec | None = None
    patterns: dict[str, str] = {}
    register_keys: RegisterKeysSpec | None = None
    rules: dict[str, ResolvedRule] = {}
    use_case = ""
    prompt_variant = ""
    for profile in profiles:
        if profile.layout is not None:
            layout = profile.layout
        if profile.citations is not None:
            patterns.update(profile.citations.patterns)
            register_keys = profile.citations.register_keys or register_keys
        use_case = profile.use_case or use_case
        prompt_variant = profile.prompt_variant or prompt_variant
        for rule_id in profile.disable:
            rules.pop(rule_id, None)
        for spec in profile.rules:
            source = RuleSource(
                document=spec.source.document or profile.source.document,
                locator=spec.source.locator,
                quote=spec.source.quote,
                url=profile.source.url,
            )
            rules[spec.id] = ResolvedRule(
                spec=spec, profile_id=profile.id, layer=spec.layer or profile.layer, source=source
            )
    if layout is None:
        raise ProfileError("no profile in the run defines a table layout")
    return RunProfile(
        profiles=profiles,
        layout=layout,
        citations=CitationsSpec(patterns=patterns, register_keys=register_keys),
        rules=list(rules.values()),
        use_case=use_case,
        prompt_variant=prompt_variant or "full",
    )


def with_citation_overrides(run: RunProfile, patterns: dict[str, str]) -> RunProfile:
    """Apply organization citation patterns (from csf-verify.org.yaml) on top of the profile's."""
    if not patterns:
        return run
    merged = dict(run.citations.patterns)
    merged.update(patterns)
    citations = run.citations.model_copy(update={"patterns": merged})
    return run.model_copy(update={"citations": citations})
