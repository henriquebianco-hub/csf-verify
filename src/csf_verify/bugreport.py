"""A redacted bug report: the shape of a run, without the text of the user's files.

``csf-verify check --report-bug`` (and the browser page) writes ``bug-report.json`` so a user
can report a false alarm, a missed problem or a crash without sharing their files. It holds:

- the tool version, Python version and operating system,
- the use case, prompt variant, profile versions and Core version,
- each input's role, file type and size (never its name),
- every finding's rule ID, severity, sheet and cell (never its message or evidence),
- the analysis's shape: sheet names and column headers that match NIST's template, outcome IDs,
  and each cell reduced to its public vocabulary (status words and prefixes from the profiles),
  citations masked letter by letter (``POL-03 §4.2`` -> ``AAA-99 §9.9``) and every other run
  of text replaced by ``<text, N chars, W words>``,
- for a crash or an input csf-verify could not read: the error type and where in csf-verify's
  code it was raised (never the error message, which can quote a file name or cell).

Redaction is an allowlist: a piece of text is kept only when it is public (it appears in a
packaged profile, the CSF 2.0 Core or NIST's template) or is reduced to a mask or a count.
Pure Python, no I/O beyond the input bytes it is given, no network.
"""

from __future__ import annotations

import json
import platform
import re
import traceback
from collections.abc import Iterator
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

from csf_verify import __version__
from csf_verify.config import load_org_config_bytes
from csf_verify.core import Core, load_core, parse_outcome_id
from csf_verify.engine import RunInputs, RunResult
from csf_verify.loaders import InputFile
from csf_verify.loaders.tabular import read_grids
from csf_verify.models import Analysis, Row
from csf_verify.profiles import (
    ALWAYS_ON,
    LayoutSpec,
    RunProfile,
    available_profiles,
    baseline_profile_id,
    resolve,
)

FILE_NAME = "bug-report.json"
FORMAT = 1
ABOUT = (
    "Made by csf-verify --report-bug. It describes the shape of your files, not their text: "
    "file names, cell text, headings, messages and evidence are left out or replaced by "
    "placeholders such as <text, 84 chars, 14 words>. Read it before you share it. "
    "See https://henriquebianco-hub.github.io/csf-verify/guide/reporting-a-problem/"
)

ID_SHAPE = re.compile(r"[A-Z]{2}(?:\.[A-Z]{2})?(?:-[A-Z]{0,2}\d{1,2})?")
# Characters a mask keeps as they are; letters become A or a, digits 9, anything else ?.
MASK_KEEP = set(" .-_:;,/§—–()[]#&+'\"")
# What may follow a leading status word or prefix ("Gap — ...", "Partial: ...").
LEAD_SEPARATOR = re.compile(r"\s*[—–\-:|;,.]")
# Punctuation at either end of a run of private text is kept ("[", "; ", "]."): it shows how
# citations and separators sit in a cell and carries no words.
_PUNCT = r"[\s,;.:()\[\]—–\-/&|\"']*"
GAP = re.compile(f"({_PUNCT})(.*?)({_PUNCT})", re.DOTALL)
# A profile parameter is public vocabulary when it reads as plain words, not a pattern.
VOCAB_SHAPE = re.compile(r"[A-Za-z(][A-Za-z0-9 ;:,'&().\-]{2,80}")
VOCAB_SKIP = re.compile(r"[\\^$*+?{}\[\]|]")


def placeholder(text: str) -> str:
    """``<text, N chars, W words>`` for a run of private text; empty for blank text."""
    s = text.strip()
    if not s:
        return ""
    words = len(s.split())
    return f"<text, {len(s)} chars, {words} word{'s' if words != 1 else ''}>"


def mask(text: str) -> str:
    """Keep only the shape of a short token: ``HCB-CBS-AC-04`` -> ``AAA-AAA-AA-99``."""
    out = []
    for c in text:
        if c.isdigit():
            out.append("9")
        elif c.isalpha():
            out.append("A" if c.isupper() else "a")
        elif c in MASK_KEEP:
            out.append(c)
        else:
            out.append("?")
    return "".join(out)


def _strings(value: Any) -> Iterator[str]:
    if isinstance(value, str):
        yield value
    elif isinstance(value, dict):
        for v in value.values():
            yield from _strings(v)
    elif isinstance(value, (list, tuple)):
        for v in value:
            yield from _strings(v)


def _norm(text: str) -> str:
    return re.sub(r"[^a-z0-9]+", " ", text.lower()).strip()


@dataclass
class Redactor:
    """Turns private text into its public shape. Built from the run's packaged profiles only
    (never from the organization config), so nothing the user wrote can widen the allowlist."""

    core: Core
    vocab: list[str]  # longest first
    sheet_names: set[str]  # normalized names of sheets and sections the profiles declare
    headers: set[str]  # normalized header names of NIST's template
    patterns: list[tuple[str, re.Pattern[str]]]  # (kind label, compiled), org patterns included
    sheet_labels: dict[str, str] = field(default_factory=dict)

    @classmethod
    def for_profile(
        cls, profile: RunProfile, org_patterns: dict[str, str] | None = None
    ) -> Redactor:
        core = load_core()
        vocab: set[str] = set()
        for rule in profile.rules:
            for s in _strings(rule.spec.params):
                s = s.strip()
                if VOCAB_SHAPE.fullmatch(s) and not VOCAB_SKIP.search(s):
                    vocab.add(s)
        layout = profile.layout
        names = {layout.sheet, *([layout.matrix] if layout.matrix else [])}
        for spec in (layout.source_register, layout.assumptions, layout.verification):
            if spec is not None:
                names.update(spec.names)
        for spec in layout.sections.values():
            names.update(spec.names)
        baseline: dict[str, str] = {}
        for p in profile.profiles:
            if p.citations is not None:
                baseline.update(p.citations.patterns)
        # The organization's own citation keys are named org-1, org-2...: a key's name can
        # carry the organization's name. Both its patterns and the defaults are masked.
        org = org_patterns or {}
        labelled = [(kind, rx) for kind, rx in sorted(baseline.items())]
        labelled += [(f"org-{i}", org[k]) for i, k in enumerate(sorted(org), start=1)]
        patterns = [(label, re.compile(rx)) for label, rx in labelled]
        return cls(
            core=core,
            vocab=sorted(vocab, key=lambda v: (-len(v), v)),
            sheet_names={_norm(n) for n in names if n},
            headers={_norm(h) for h in layout.columns.values()},
            patterns=patterns,
        )

    # --- pieces ---------------------------------------------------------------------------

    def sheet(self, name: str | None) -> str | None:
        """A sheet or heading name: kept when the profile declares it, else ``<sheet N>``."""
        if name is None:
            return None
        if _norm(name) in self.sheet_names:
            return name
        if name not in self.sheet_labels:
            self.sheet_labels[name] = f"<sheet {len(self.sheet_labels) + 1}>"
        return self.sheet_labels[name]

    def header(self, text: str) -> str:
        s = text.strip()
        if not s or re.fullmatch(r"[A-Z]{1,2}", s) or _norm(s) in self.headers:
            return s
        return placeholder(s)

    def outcome_id(self, value: str | None) -> str | None:
        """An outcome ID: kept when it is shaped like a CSF ID (``GV.OC-01``, ``ID.AM-1``,
        ``ID.IM-P1``), masked when it is a short token, otherwise a placeholder."""
        if value is None:
            return None
        s = value.strip()
        if not s or ID_SHAPE.fullmatch(s) or self.core.get(s) is not None:
            return s
        if len(s) <= 24 and not re.search(r"\s", s):
            return mask(s)
        return placeholder(s)

    def id_cell(self, raw: str) -> str:
        """The raw outcome ID cell: its ID, the characters that follow it, then a placeholder."""
        s = raw.strip()
        oid = parse_outcome_id(s)
        if oid == s:
            return self.outcome_id(s) or ""
        if s.startswith(oid) and ID_SHAPE.fullmatch(oid):
            rest = s[len(oid) :]
            sep = re.match(r"[^A-Za-z0-9]{0,3}", rest)
            joint = sep.group(0) if sep else ""
            return f"{oid}{mask(joint)}{placeholder(rest[len(joint) :])}"
        return self.outcome_id(s) or ""

    def outcome_text(self, oid: str, text: str) -> str:
        element = self.core.get(oid)
        if element is not None and _norm(text) in {_norm(element.text), _norm(element.name)}:
            return "<CSF Core text>"
        return self.text(text)

    def text(self, value: str) -> str:
        """A cell reduced to public vocabulary, masked citations and placeholders."""
        s = value.strip()
        if not s:
            return ""
        low = s.lower()
        for term in self.vocab:
            if low == term.lower():
                return s
        head, rest = "", s
        for term in self.vocab:
            if not low.startswith(term.lower()):
                continue
            after = s[len(term) :]
            if term[-1].isalnum():
                sep = LEAD_SEPARATOR.match(after)
                if sep is None and after.strip():
                    continue  # "Open ports" does not start with the status word "Open"
                head = s[: len(term)] + (sep.group(0) if sep else "")
            else:
                head = s[: len(term)]
            rest = s[len(head) :]
            break
        return (head + self._inline(rest)).strip()

    def _inline(self, text: str) -> str:
        spans: list[tuple[int, int, str]] = []
        for kind, rx in self.patterns:
            for m in rx.finditer(text):
                if m.end() > m.start():
                    spans.append((m.start(), m.end(), f"<cite:{kind} {mask(m.group(0))}>"))
        low = text.lower()
        for term in self.vocab:
            if term.startswith("("):  # a marker such as "(documented process; not observed)"
                start = low.find(term.lower())
                while start != -1:
                    spans.append((start, start + len(term), term))
                    start = low.find(term.lower(), start + len(term))
        spans.sort(key=lambda t: (t[0], -(t[1] - t[0])))
        out: list[str] = []
        pos = 0
        for start, end, shown in spans:
            if start < pos:
                continue  # overlaps a piece already kept
            out.append(self._gap(text[pos:start]))
            out.append(shown)
            pos = end
        out.append(self._gap(text[pos:]))
        return "".join(out)

    @staticmethod
    def _gap(text: str) -> str:
        """Private text between kept pieces: its punctuation at either end stays (so brackets
        and separators around a citation show), the words in between become a placeholder."""
        m = GAP.fullmatch(text)
        if m is None:  # pragma: no cover - the pattern matches any text
            return placeholder(text)
        lead, core, trail = (re.sub(r"\s+", " ", g) for g in m.groups())
        if not core.strip():
            return lead + trail
        return f"{lead}{placeholder(core)}{trail}"

    # --- whole structures -----------------------------------------------------------------

    def row(self, row: Row, layout: LayoutSpec) -> dict[str, Any]:
        cells: dict[str, str] = {}
        for column, value in sorted(row.cells.items(), key=lambda kv: (len(kv[0]), kv[0])):
            if column == layout.outcome_id_column:
                shown = self.id_cell(value)
            elif column == layout.outcome_text_column:
                shown = self.outcome_text(row.outcome_id, value)
            else:
                shown = self.text(value)
            cells[self.column(column)] = shown
        return {
            "row": row.row,
            "sheet": self.sheet(row.sheet),
            "outcome_id": self.outcome_id(row.outcome_id),
            "cells": cells,
        }

    @staticmethod
    def column(name: str) -> str:
        # Column keys are letters, or the loader's own keys for a written report (S, E).
        return name if re.fullmatch(r"[A-Z]{1,3}", name) else mask(name)


def _input_list(inputs: RunInputs) -> list[dict[str, Any]]:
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
    out = [{"role": role, "type": _file_type(f), "bytes": len(f.data)} for role, f in files]
    return sorted(out, key=lambda d: (d["role"] != "analysis", d["role"], d["type"], d["bytes"]))


def _file_type(f: InputFile) -> str:
    suffix = Path(f.name).suffix.lower()
    return suffix if re.fullmatch(r"\.[a-z0-9]{1,5}", suffix) else "<other>"


def _org_config(inputs: RunInputs) -> tuple[dict[str, Any] | None, dict[str, str]]:
    if inputs.org_config is None:
        return None, {}
    try:
        org = load_org_config_bytes(inputs.org_config.data)
    except Exception:  # an unreadable config is described by the error block instead
        return {"readable": False}, {}
    patterns = dict(org.citations.patterns) if org.citations else {}
    return (
        {
            "readable": True,
            "fields": sorted(org.model_fields_set),
            "citation_kinds": len(patterns),
            "record_checks": len(org.record_checks),
        },
        patterns,
    )


def _profile_for(inputs: RunInputs, result: RunResult | None) -> RunProfile | None:
    if result is not None:
        return result.profile
    try:
        return resolve([*ALWAYS_ON, baseline_profile_id(inputs.use_case, inputs.prompt_variant)])
    except Exception:
        return None


def _type_name(exc: BaseException) -> str:
    cls = type(exc)
    return (
        cls.__qualname__ if cls.__module__ == "builtins" else f"{cls.__module__}.{cls.__qualname__}"
    )


def _error(exc: BaseException) -> dict[str, Any]:
    """The error's type and where csf-verify raised it. Never the message: it can quote a file
    name, a sheet name or a cell."""
    frames: list[dict[str, Any]] = []
    for fs in traceback.extract_tb(exc.__traceback__):
        parts = Path(fs.filename).parts
        if "csf_verify" not in parts:
            continue  # a library's frame would show a path on the user's computer
        module = "/".join(parts[len(parts) - 1 - parts[::-1].index("csf_verify") :])
        frames.append({"file": module, "line": fs.lineno, "function": fs.name})
    chain: list[str] = []
    cause: BaseException | None = exc.__cause__ or exc.__context__
    while cause is not None and len(chain) < 3:
        chain.append(_type_name(cause))
        cause = cause.__cause__ or cause.__context__
    code = type(exc).__name__
    if frames:
        last = frames[-1]
        code += f" at {str(last['file']).removeprefix('csf_verify/')}:{last['function']}"
    return {
        "code": code,  # short and stable across releases: quote it in the issue title
        "type": _type_name(exc),
        "caused_by": chain,
        "where": frames[-8:],
    }


def _workbook(
    analysis_file: InputFile, red: Redactor, layout: LayoutSpec, table_sheet: str | None
) -> dict[str, Any]:
    if analysis_file.suffix not in (".xlsx", ".xlsm", ".csv"):
        return {}
    try:
        grids = read_grids(analysis_file)
    except Exception:
        return {"readable": False}
    sheets = []
    header: list[str] = []
    for title, grid in grids.items():
        shown = red.sheet(title) if analysis_file.suffix != ".csv" else "<csv>"
        sheets.append(
            {"name": shown, "rows": len(grid), "columns": max((len(r) for r in grid), default=0)}
        )
        if title == table_sheet and len(grid) >= layout.header_row:
            header = [red.header(h) for h in grid[layout.header_row - 1]]
    return {"readable": True, "sheets": sheets, "table_header": header}


def _analysis(analysis: Analysis, red: Redactor, layout: LayoutSpec) -> dict[str, Any]:
    out: dict[str, Any] = {
        "format": analysis.format,
        "table_sheet": red.sheet(analysis.sheet),
        "rows": [red.row(r, layout) for r in analysis.rows],
    }
    if analysis.matrix is not None:
        out["matrix"] = [red.row(r, layout) for r in analysis.matrix]
    if analysis.sections:
        out["sections"] = {
            key: {
                "present": s.present,
                "sheet": red.sheet(s.sheet),
                "text": placeholder(s.text),
            }
            for key, s in sorted(analysis.sections.items())
        }
    if analysis.source_register is not None:
        out["source_register"] = [
            {"row": e.row, "id": mask(e.id), "title": placeholder(e.title)}
            for e in analysis.source_register
        ]
    if analysis.assumptions is not None:
        out["assumptions"] = [
            {"row": e.row, "outcome_id": red.outcome_id(e.outcome_id), "text": placeholder(e.text)}
            for e in analysis.assumptions
        ]
    return out


def bug_report(
    inputs: RunInputs,
    result: RunResult | None = None,
    error: BaseException | None = None,
) -> dict[str, Any]:
    """The redacted bug report for a run that finished (``result``) or stopped (``error``)."""
    org_info, org_patterns = _org_config(inputs)
    profile = _profile_for(inputs, result)
    packaged = available_profiles()
    data: dict[str, Any] = {
        "bundle": "csf-verify bug report",
        "format": FORMAT,
        "about": ABOUT,
        "tool": {
            "version": __version__,
            "python": platform.python_version(),
            "platform": platform.system() or "unknown",
        },
        "run": {
            "use_case": inputs.use_case,
            "prompt_variant": inputs.prompt_variant,
            "extra_profiles": [p if p in packaged else "<unknown>" for p in inputs.extra_profiles],
            "ai": inputs.judge is not None,
        },
        "inputs": _input_list(inputs),
        "org_config": org_info,
        "error": _error(error) if error is not None else None,
    }
    if profile is None:
        return data
    red = Redactor.for_profile(profile, org_patterns)
    if result is None:
        data["analysis"] = {"workbook": _workbook(inputs.analysis, red, profile.layout, None)}
        return data
    report = result.report
    data["run"].update(
        profiles=[{"id": p.id, "version": p.version} for p in report.run.profiles],
        core=report.run.core.version,
    )
    if report.run.ai is not None:
        data["run"]["ai"] = {
            "provider": report.run.ai.provider,
            "prompt_version": report.run.ai.prompt_version,
            "calls": report.run.ai.calls,
            "cached": report.run.ai.cached,
            "limit_reached": report.run.ai.limit_reached,
        }
    data["result"] = {
        "summary": report.summary.model_dump(),
        "not_run": [r.model_dump() for r in report.run.not_run],
        "findings": [
            {
                "rule_id": f.rule_id,
                "severity": f.severity,
                "layer": f.layer,
                "sheet": red.sheet(f.location.sheet),
                "cell": f.location.cell,
                "row": f.location.row,
                "outcome_id": red.outcome_id(f.location.outcome_id),
            }
            for f in report.findings
        ],
    }
    analysis = _analysis(result.analysis, red, profile.layout)
    analysis["workbook"] = _workbook(inputs.analysis, red, profile.layout, result.analysis.sheet)
    data["analysis"] = analysis
    return data


def to_bytes(data: dict[str, Any]) -> bytes:
    """Stable JSON (sorted keys), so the same run gives the same bytes."""
    return (json.dumps(data, indent=1, sort_keys=True, ensure_ascii=False) + "\n").encode("utf-8")


def bug_report_bytes(
    inputs: RunInputs, result: RunResult | None = None, error: BaseException | None = None
) -> bytes:
    return to_bytes(bug_report(inputs, result, error))
