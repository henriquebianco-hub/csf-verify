"""report.html: one self-contained, interactive file. A pure function of the findings report
and the Core, so the CLI and the later browser build produce the same bytes."""

from __future__ import annotations

import base64
import hashlib
import re
from functools import cache
from importlib import resources

from jinja2 import Environment, StrictUndefined
from markupsafe import Markup

from csf_verify.core import Core
from csf_verify.models import FindingsReport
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

from . import charts

VERDICT_SYMBOL = {"error": "✕", "warning": "!", "clean": "✓"}


def _asset(name: str) -> str:
    return resources.files("csf_verify.report.html").joinpath(name).read_text(encoding="utf-8")


@cache
def _env() -> Environment:
    env = Environment(autoescape=True, undefined=StrictUndefined, keep_trailing_newline=True)
    env.globals.clear()
    env.filters["tight"] = _tight
    return env


_BETWEEN_TAGS = re.compile(r">\s*\n\s*<")


def _tight(markup: str) -> Markup:
    """Drop whitespace-only text between tags when it spans a line break.

    Used on the findings rows and details, where every line break in the template becomes a
    text node; with thousands of findings those nodes cost load time (R14). Only line breaks
    between block elements are in those parts of the template, so the visible text is the
    same.
    """
    return Markup(_BETWEEN_TAGS.sub("><", str(markup)))


def script_hash(script: str) -> str:
    digest = hashlib.sha256(script.encode("utf-8")).digest()
    return "sha256-" + base64.b64encode(digest).decode("ascii")


def render_html(report: FindingsReport, core: Core) -> str:
    view = build_view(report, core)
    js = _asset("report.js")
    if "</script" in js.lower():
        raise ValueError("report.js must not contain a closing script tag")
    template = _env().from_string(_asset("report.html.j2"))
    analysis = next((i.name for i in report.run.inputs if i.role == "analysis"), "analysis")
    outcomes = sorted(
        {v.f.location.outcome_id for v in view.findings if v.f.location.outcome_id},
        key=lambda o: ({oid: i for i, oid in enumerate(core.ids())}.get(o, 10**6), o),
    )
    result = verdict(report)
    return template.render(
        verdict=result,
        verdict_symbol=VERDICT_SYMBOL[result.kind],
        error_rows=rows_with_error(report),
        run=report.run,
        summary=report.summary,
        view=view,
        analysis_name=analysis,
        outcomes=outcomes,
        severities=SEVERITIES,
        symbols=SEVERITY_SYMBOL,
        sev_labels=SEVERITY_LABEL,
        layers=LAYERS,
        layer_labels=LAYER_LABEL,
        quote=QUALIFIED_REVIEW_QUOTE,
        quote_source=QUALIFIED_REVIEW_SOURCE,
        disclaimer=DISCLAIMER,
        chart_functions=charts.function_bars(view.function_bars),
        chart_map=charts.outcome_map(view.map_groups),
        chart_rules=charts.top_rules(view.rule_bars),
        css=Markup(_asset("report.css")),
        js=Markup(js),
        script_hash=script_hash(js),
        rules=report.rules,
        not_run_intro=NOT_RUN_INTRO,
        not_run_text=not_run_text,
    )
