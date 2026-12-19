"""What every check sees: the loaded inputs, the run profile and the rule being run."""

from __future__ import annotations

import re
from dataclasses import dataclass, field, replace
from functools import cached_property

from pydantic import BaseModel, ConfigDict

from csf_verify.ai.judge import Judge
from csf_verify.config import OrgConfig
from csf_verify.core import CSF, Core, level_of, load_catalog
from csf_verify.loaders import InputFile
from csf_verify.models import (
    Analysis,
    Citation,
    Finding,
    Location,
    Record,
    RegisterEntry,
    Row,
    Source,
    finding_id,
)
from csf_verify.profiles import CitationsSpec, LayoutSpec, ResolvedRule

DASHES = "—–-"


class Params(BaseModel):
    """Base for each check type's parameters (validated from the profile's ``params``)."""

    model_config = ConfigDict(extra="forbid", frozen=True)


class LevelParams(Params):
    level: str = "subcategory"  # function | category | subcategory | rollup | all


ROLLUP_LEVELS = ("function", "category")


class Missing(BaseModel):
    """An input a rule needed and did not get. ``partial``: the rule still ran in part."""

    model_config = ConfigDict(frozen=True)

    input: str
    partial: bool = False


@dataclass(frozen=True)
class CheckContext:
    core: Core
    analysis: Analysis
    layout: LayoutSpec
    citations: CitationsSpec
    org: OrgConfig = field(default_factory=OrgConfig)
    org_register: list[RegisterEntry] | None = None
    sources: list[Source] | None = None
    records: dict[str, list[Record]] = field(default_factory=dict)
    risk_register: list[Record] | None = None
    community_profile: InputFile | None = None  # the outcomes a community profile selects
    rule: ResolvedRule | None = None
    judge: Judge | None = None  # set only for a run with --ai

    def for_rule(self, rule: ResolvedRule) -> CheckContext:
        return replace(self, rule=rule)

    def catalog(self, name: str) -> Core:
        """The catalog a rule names: the run's CSF Core for ``csf-2.0``, else a packaged
        snapshot (``privacy-framework-1.0``)."""
        return self.core if name == CSF else load_catalog(name)

    # --- helpers for checks ---------------------------------------------------------------

    def finding(
        self, location: Location, message: str, evidence: str = "", discriminator: str = ""
    ) -> Finding:
        if self.rule is None:
            raise RuntimeError("finding() called outside a rule")
        return Finding(
            id=finding_id(self.rule.spec.id, location, discriminator),
            rule_id=self.rule.spec.id,
            severity=self.rule.spec.severity,
            layer=self.rule.layer,
            location=location,
            message=message,
            evidence=evidence,
            rule_source=self.rule.source,
        )

    def at(self, row: Row, column: str | None) -> Location:
        return Location(sheet=row.sheet, row=row.row, column=column, outcome_id=row.outcome_id)

    def rows(self, level: str = "subcategory") -> list[Row]:
        """Rows at ``level``: function, category, subcategory, ``rollup`` (Function and
        Category rows together) or ``all``."""
        if level == "all":
            return list(self.analysis.rows)
        wanted = ROLLUP_LEVELS if level == "rollup" else (level,)
        return [r for r in self.analysis.rows if level_of(r.outcome_id) in wanted]

    def column_name(self, column: str) -> str:
        return self.layout.columns.get(column, "")

    def where(self, column: str) -> str:
        """How a message names a column: "Column G" in a workbook, "The status" in a report."""
        if self.analysis.format != "workbook":
            name = self.column_name(column) or column
            return f"The {name[0].lower()}{name[1:]}"
        return f"Column {column}"

    @cached_property
    def _patterns(self) -> list[tuple[str, re.Pattern[str]]]:
        return [(k, re.compile(p)) for k, p in sorted(self.citations.patterns.items())]

    def citations_in(self, text: str, column: str, row: int) -> list[Citation]:
        found: list[tuple[int, Citation]] = []
        for kind, rx in self._patterns:
            for m in rx.finditer(text):
                locator = m.groupdict().get("locator") or ""
                found.append(
                    (
                        m.start(),
                        Citation(
                            raw=m.group(0),
                            kind=kind,
                            target_id=m.group("id"),
                            locator=locator,
                            column=column,
                            row=row,
                        ),
                    )
                )
        found += self._register_key_citations(text, column, row, found)
        return [c for _, c in sorted(found, key=lambda t: (t[0], t[1].target_id))]

    @cached_property
    def _other_keys(self) -> list[tuple[re.Pattern[str], str, str]]:
        """Keys the analysis's register defines outside the citation patterns, longest first,
        each with its kind (see ``RegisterKeysSpec``)."""
        spec = self.citations.register_keys
        if spec is None or not self.analysis.source_register:
            return []
        out: list[tuple[re.Pattern[str], str, str]] = []
        seen: set[str] = set()
        for entry in sorted(self.analysis.source_register, key=lambda e: -len(e.id)):
            if entry.id in seen or any(rx.fullmatch(entry.id) for _, rx in self._patterns):
                continue
            seen.add(entry.id)
            text = f" {entry.title.lower()} "
            kind = next(
                (
                    k
                    for k, ws in spec.kind_words.items()
                    if any(re.search(rf"\b{re.escape(w.lower())}\b", text) for w in ws)
                ),
                spec.other_kind,
            )
            rx = re.compile(
                rf"(?<![\w&-]){re.escape(entry.id)}(?![\w&-])"
                r"(?:\s*§\s*(?P<locator>[0-9][0-9.]*[0-9a-z]?))?"
            )
            out.append((rx, kind, entry.id))
        return out

    def _register_key_citations(
        self, text: str, column: str, row: int, found: list[tuple[int, Citation]]
    ) -> list[tuple[int, Citation]]:
        """Register keys outside the patterns, where they appear inside square brackets and not
        inside a citation the patterns already found."""
        if not self._other_keys:
            return []
        taken = [(start, start + len(c.raw)) for start, c in found]
        out: list[tuple[int, Citation]] = []
        for bracket in re.finditer(r"\[[^\]]*\]", text):
            for rx, kind, key in self._other_keys:
                for m in rx.finditer(text, bracket.start(), bracket.end()):
                    span = (m.start(), m.end())
                    if any(a < span[1] and span[0] < b for a, b in taken):
                        continue
                    taken.append(span)
                    out.append(
                        (
                            m.start(),
                            Citation(
                                raw=m.group(0),
                                kind=kind,
                                target_id=key,
                                locator=m.group("locator") or "",
                                column=column,
                                row=row,
                                in_scheme=False,
                            ),
                        )
                    )
        return out

    def register_ids(self) -> set[str] | None:
        if self.analysis.source_register is None:
            return None
        return {e.id for e in self.analysis.source_register}


CITATION_KEYS_INPUT = "citations in --org-config"


def citation_keys_missing(ctx: CheckContext, kinds: list[str] | None = None) -> list[Missing]:
    """What a citation-reading rule lacks when no citation key it reads is declared: without a
    pattern it can find no citation, so it would pass every row without having checked any.
    ``kinds``: the citation kinds the rule reads (empty or None: any kind)."""
    declared = ctx.citations.patterns
    if not declared or (kinds and not any(k in declared for k in kinds)):
        return [Missing(input=CITATION_KEYS_INPUT)]
    return []


def split_prefix(text: str, prefixes: list[str]) -> tuple[str | None, str]:
    """Return (prefix, rest) when ``text`` starts with one of ``prefixes`` followed by a dash,
    colon or the end of the text. Matching ignores case; the canonical prefix is returned."""
    stripped = text.lstrip()
    for prefix in sorted(prefixes, key=len, reverse=True):
        if stripped[: len(prefix)].lower() != prefix.lower():
            continue
        rest = stripped[len(prefix) :]
        if not rest or rest[0].isspace() or rest[0] in f":{DASHES}":
            return prefix, rest.strip().lstrip(f":{DASHES}").strip()
    return None, stripped
