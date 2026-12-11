"""Static checks on report.html: one self-contained file (R2), a CSP that matches the inlined
script, and analysis text that can never run as code (R12)."""

from __future__ import annotations

import io
import re
from html.parser import HTMLParser
from pathlib import Path

import openpyxl
import pytest

from csf_verify.core import load_core
from csf_verify.engine import RunInputs, run
from csf_verify.loaders import InputFile
from csf_verify.report.html import render_html, script_hash
from csf_verify.report.markdown import render_markdown
from tests.conftest import EXAMPLE
from tests.helpers import LAYOUT

EXPECTED_HTML = (EXAMPLE / "expected" / "report.html").read_text(encoding="utf-8")
UC3_HTML = (EXAMPLE / "uc3" / "expected" / "report.html").read_text(encoding="utf-8")
BOTH = pytest.mark.parametrize("html", [EXPECTED_HTML, UC3_HTML], ids=["uc2", "uc3"])
PAYLOAD = '<script>alert(1)</script><img src=x onerror=alert(2)><a href="javascript:alert(3)">x</a>'


class Collector(HTMLParser):
    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.tags: list[tuple[str, dict[str, str | None]]] = []
        self.scripts: list[str] = []
        self._in_script = False

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        self.tags.append((tag, dict(attrs)))
        if tag == "script":
            self._in_script = True
            self.scripts.append("")

    def handle_endtag(self, tag: str) -> None:
        if tag == "script":
            self._in_script = False

    def handle_data(self, data: str) -> None:
        if self._in_script:
            self.scripts[-1] += data


def parse(html: str) -> Collector:
    c = Collector()
    c.feed(html)
    return c


REMOTE = re.compile(r"^(https?:)?//", re.IGNORECASE)


@BOTH
def test_single_file_with_no_external_references(html: str) -> None:
    """R2."""
    doc = parse(html)
    for tag, attrs in doc.tags:
        assert not (
            tag in ("script", "img", "iframe", "audio", "video", "source", "embed", "object")
            and attrs.get("src")
        ), tag
        if tag == "link":
            raise AssertionError(f"<link> found: {attrs}")
        for name in ("src", "srcset", "poster", "data", "action", "formaction", "background"):
            assert name not in attrs, (tag, name)
        if tag == "a" and attrs.get("href"):
            href = attrs["href"] or ""
            # Plain links open only when clicked; nothing loads on open.
            assert href.startswith("#") or REMOTE.match(href), href
    assert "@import" not in html
    assert not re.search(r"url\(\s*['\"]?(https?:)?//", html)


@BOTH
def test_csp_allows_only_the_inlined_script(html: str) -> None:
    doc = parse(html)
    csp = next(
        a["content"]
        for t, a in doc.tags
        if t == "meta" and a.get("http-equiv") == "Content-Security-Policy"
    )
    assert csp is not None
    assert "default-src 'none'" in csp and "connect-src" not in csp
    assert len(doc.scripts) == 1
    assert f"script-src '{script_hash(doc.scripts[0])}'" in csp


@BOTH
def test_size_budget(html: str) -> None:
    assert len(html.encode("utf-8")) < 500_000


def _hostile_inputs(tmp_path: Path) -> RunInputs:
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = LAYOUT.sheet
    ws.append(list(LAYOUT.columns.values()))
    for oid, text in [("GV.OC-01", "x"), ("GV.OC-02", "y"), (f"GV.OC-03{PAYLOAD}", "z")]:
        row = [oid, f"{text} {PAYLOAD}"] + [PAYLOAD] * 17
        row[6] = f"Strength — {PAYLOAD} [POL-X{PAYLOAD}]"
        row[7] = f"Strength — all devices supported {PAYLOAD} [RR-01; INT-{PAYLOAD}]"
        ws.append(row)
    reg = wb.create_sheet("Source register")
    reg.append(["ID", "Source"])
    reg.append(["RR-01", f"Risk entry R-01 {PAYLOAD}"])
    reg.append([f"POL-Z {PAYLOAD}", PAYLOAD])
    asm = wb.create_sheet("Assumptions")
    asm.append(["GV.OC-01", PAYLOAD])
    buf = io.BytesIO()
    wb.save(buf)
    org = f"""
organization: "{PAYLOAD.replace('"', "'")}"
assessment_date: 2026-01-01
record_checks:
  - id: x
    description: "all devices are supported"
    record_set: inv
    columns: [H]
    claim_pattern: "all devices"
    field: end
    op: date_on_or_after
    value: "{{assessment_date}}"
""".encode()
    inv = f'id,end\n"{PAYLOAD.replace(chr(34), chr(39))}",2020-01-01\n'.encode()
    risks = f"id,status\nR-01,Open {PAYLOAD.replace(chr(34), chr(39))}\n".encode()
    regcsv = f'id,title,path\nPOL-A,"{PAYLOAD.replace(chr(34), chr(39))}",missing.md\n'.encode()
    return RunInputs(
        analysis=InputFile("hostile<b>.xlsx", buf.getvalue()),
        org_config=InputFile("org.yaml", org),
        records=[InputFile("inv.csv", inv)],
        risk_register=InputFile("risks.csv", risks),
        register=InputFile("reg.csv", regcsv),
        sources=[InputFile(f"doc{PAYLOAD[:8]}.md", b"text")],
    )


def test_analysis_text_never_runs_as_code(tmp_path: Path) -> None:
    """R12: markup and script in every cell stay text."""
    result = run(_hostile_inputs(tmp_path))
    assert result.report.findings, "the hostile fixture should produce findings"
    assert any(PAYLOAD in f.evidence for f in result.report.findings)
    html = render_html(result.report, load_core())
    doc = parse(html)
    assert len(doc.scripts) == 1 and "alert(" not in doc.scripts[0]
    for tag, attrs in doc.tags:
        assert tag != "img", "markup from a cell became an element"
        for name, value in attrs.items():
            assert not name.startswith("on"), (tag, name)
            assert not (value or "").strip().lower().startswith("javascript:"), (tag, name)
    assert "&lt;script&gt;alert(1)&lt;/script&gt;" in html
    md = render_markdown(result.report, load_core())
    assert "<script>" not in md and "<img" not in md


@pytest.mark.parametrize("needle", ["Extension, not NIST guidance", "AI-assisted, advisory"])
def test_layer_labels_are_shown(needle: str) -> None:
    assert needle in EXPECTED_HTML


def test_extension_findings_carry_their_label() -> None:
    """R13: an extension finding says "Extension, not NIST guidance" in its detail."""
    from csf_verify.report.json import from_json

    report = from_json((EXAMPLE / "expected" / "findings.json").read_text(encoding="utf-8"))
    first = report.findings[0].model_copy(update={"layer": "extension"})
    ai = report.findings[1].model_copy(update={"layer": "ai-advisory"})
    report = report.model_copy(update={"findings": [first, ai, *report.findings[2:]]})
    html = render_html(report, load_core())
    assert '<p class="layer-label">Extension, not NIST guidance</p>' in html
    assert '<p class="layer-label">AI-assisted, advisory</p>' in html
