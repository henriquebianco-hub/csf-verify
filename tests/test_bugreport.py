"""The redacted bug report (--report-bug) never carries text from the user's files.

The tests plant made-up "canary" words in every place a user's text can be (cells, headers, sheet
and heading names, file names, the organization config, citation keys, sources, error messages)
and check that none reaches the bug report. They also check the stronger property: every word in
a bug report comes from csf-verify itself (its code and profiles), so text the
tests did not think of cannot leak either.
"""

from __future__ import annotations

import json
import platform
import random
import re
from pathlib import Path
from typing import Any

import openpyxl
import pytest
from typer.testing import CliRunner

from csf_verify import browser
from csf_verify.bugreport import FILE_NAME, Redactor, bug_report_bytes, mask, placeholder
from csf_verify.cli import app
from csf_verify.core import load_core
from csf_verify.engine import RunInputs, run
from csf_verify.examples import DEMO_USE_CASES, check_args, copy_examples, example_inputs
from csf_verify.loaders import InputFile
from csf_verify.profiles import baseline_profile_id, resolve
from tests.conftest import EXAMPLE, ROOT

CANARIES = ("zorblax", "quillfeather", "vantorian", "snickerwhit", "Mrrglewood")
CANARY_RE = re.compile("|".join(CANARIES), re.IGNORECASE)
SECRET = "Zorblax Quillfeather Vantorian"  # an organization's name, say


def _public_words() -> set[str]:
    texts = [
        *(p.read_text("utf-8") for p in (ROOT / "src/csf_verify").rglob("*.py")),
        *(p.read_text("utf-8") for p in (ROOT / "profiles").rglob("*.yaml")),
        platform.system(),
    ]
    return {w.lower() for t in texts for w in re.findall(r"[A-Za-z]{3,}", t)}


PUBLIC = _public_words()


def _strings(value: Any) -> list[str]:
    if isinstance(value, str):
        return [value]
    if isinstance(value, dict):
        return [s for k, v in value.items() for s in (k, *_strings(v))]
    if isinstance(value, list):
        return [s for v in value for s in _strings(v)]
    return []


def assert_no_user_text(data: bytes) -> dict[str, Any]:
    """No canary, and every word is csf-verify's own or a mask (letters become A or a)."""
    text = data.decode("utf-8")
    assert not CANARY_RE.search(text), CANARY_RE.findall(text)
    parsed: dict[str, Any] = json.loads(text)
    # The types of the exceptions behind an error are Python's or a library's, not the user's.
    shown = {**parsed, "error": {**parsed["error"], "caused_by": []}} if parsed["error"] else parsed
    foreign = {
        w
        for s in _strings(shown)
        for w in re.findall(r"[A-Za-z]{3,}", s)
        if w.lower() not in PUBLIC and set(w) - {"A", "a"}
    }
    assert foreign == set()
    return parsed


# --- a workbook full of canaries ---------------------------------------------------------


def _canary_workbook(path: Path) -> None:
    core = load_core()
    profile = resolve(["csf-2.0", baseline_profile_id("uc2")])
    wb = openpyxl.Workbook()
    ws = wb.active
    assert ws is not None
    ws.title = profile.layout.sheet
    headers = [profile.layout.columns[c] for c in "ABCDEFGH"]
    headers[3] = "Zorblax rationale column"  # a header the user renamed
    ws.append(headers)
    for n, oid in enumerate(core.ids("subcategory")):
        g = f"{SECRET} keeps a policy, see POL-03 §4.2 and ZBX-1234."
        h = [
            "Partial — Quillfeather staff do this weekly [INT-CISO; RR-07].",
            "Gap — Vantorian has no snickerwhit process.",
            "Strength: Mrrglewood corroborates it (documented process; not observed).",
            "Undetermined",
            "Snickerwhit",
            f"Open {SECRET} ports",
        ][n % 6]
        oid_cell = oid if n % 7 else f"{oid}.Zorblax outcome"
        ws.append([oid_cell, f"Quillfeather outcome {n}", "Yes", "", "", "", g, h])
    ws.append(["Zorblax", "Vantorian free text in the ID column"])
    ws.append(["Quillfeather Snickerwhit Vantorian Mrrglewood", "x"])
    other = wb.create_sheet("Zorblax notes")
    other.append(["Vantorian", "Quillfeather"])
    reg = wb.create_sheet("Source register")
    reg.append(["POL-03", "Zorblax Information Security Policy"])
    reg.append(["INT-CISO", "Quillfeather interview"])
    reg.append(["ZBX-1234", "Vantorian requirement"])
    assumptions = wb.create_sheet("Assumptions & evidence gaps")
    assumptions.append(["GV.OC-01", "Snickerwhit assumption about Mrrglewood"])
    wb.save(path)


def _canary_inputs(tmp_path: Path) -> RunInputs:
    analysis = tmp_path / "zorblax-bank-analysis.xlsx"
    _canary_workbook(analysis)
    org = tmp_path / "quillfeather.org.yaml"
    org.write_text(
        f"organization: {SECRET}\n"
        "citations:\n  patterns:\n"
        "    zorblax_requirements: '(?P<id>\\bZBX-[0-9]+)'\n",
        "utf-8",
    )
    sources = tmp_path / "vantorian-policy.md"
    sources.write_text(f"# {SECRET} policy\n\n## 4.2 Snickerwhit\n\nMrrglewood text.\n", "utf-8")
    register = tmp_path / "snickerwhit-register.csv"
    register.write_text(
        "id,title,path,type\nPOL-03,Zorblax policy,vantorian-policy.md,policy\n", "utf-8"
    )
    return RunInputs(
        analysis=InputFile.from_path(analysis),
        use_case="uc2",
        org_config=InputFile.from_path(org),
        sources=[InputFile.from_path(sources)],
        register=InputFile.from_path(register),
    )


def test_canary_workbook_leaks_nothing(tmp_path: Path) -> None:
    inputs = _canary_inputs(tmp_path)
    result = run(inputs)
    assert result.report.findings  # the run found problems, so findings are in the report
    data = assert_no_user_text(bug_report_bytes(inputs, result))
    # ... and the report still says what a maintainer needs.
    assert data["run"]["use_case"] == "uc2"
    assert {i["role"] for i in data["inputs"]} >= {"analysis", "org-config", "source"}
    assert data["org_config"]["fields"] == ["citations", "organization"]
    findings = data["result"]["findings"]
    assert len(findings) == len(result.report.findings)
    assert all(f["rule_id"] and "message" not in f and "evidence" not in f for f in findings)
    rows = {r["row"]: r for r in data["analysis"]["rows"]}
    assert rows[3]["cells"]["H"].startswith("Gap — <text, ")
    assert rows[2]["cells"]["H"].startswith("Partial — <text, ")
    assert "[<cite:interview AAA-AAAA>; <cite:risk AA-99>]." in rows[2]["cells"]["H"]
    assert "(documented process; not observed)" in rows[4]["cells"]["H"]
    assert rows[5]["cells"]["H"] == "Undetermined"
    assert rows[7]["cells"]["H"].startswith("<text, ")  # "Open ..." is not the status "Open"
    assert "<cite:policy AAA-99 §9.9>" in rows[2]["cells"]["G"]
    assert "<cite:org-1 AAA-9999>." in rows[2]["cells"]["G"]
    assert rows[2]["cells"]["B"].startswith("<text, ")
    assert rows[3]["cells"]["A"] == rows[3]["outcome_id"] == "GV.OC-02"
    assert rows[2]["cells"]["A"] == "GV.OC-01.<text, 15 chars, 2 words>"
    assert rows[9]["cells"]["A"].startswith("GV.RM-03.<text, ")
    header = data["analysis"]["workbook"]["table_header"]
    assert header[0] == "CSF Outcome (Function, Category, or Subcategory)"
    assert header[3].startswith("<text, ")
    sheets = [s["name"] for s in data["analysis"]["workbook"]["sheets"]]
    assert "Current and Target Profile" in sheets and "Source register" in sheets
    assert any(re.fullmatch(r"<sheet \d+>", s) for s in sheets)


def test_uc1_report_headings_and_text_leak_nothing(tmp_path: Path) -> None:
    md = (EXAMPLE / "clean" / "analysis-uc1-clean.md").read_text("utf-8")
    md = md.replace("Larkspur Fleet Services", SECRET)
    md = re.sub(r"(?m)^(#+ .*)$", r"\1 Quillfeather", md)  # every heading
    md = re.sub(r"(?m)^([A-Z][^#\n*|].{20,})$", r"\1 Snickerwhit Mrrglewood said so.", md)
    analysis = tmp_path / "zorblax-review.md"
    analysis.write_text(md, "utf-8")
    org = (EXAMPLE / "uc1" / "csf-verify.org.yaml").read_text("utf-8")
    org = org.replace("Larkspur Fleet Services", SECRET)
    inputs = RunInputs(
        analysis=InputFile.from_path(analysis),
        use_case="uc1",
        org_config=InputFile(name="vantorian.org.yaml", data=org.encode("utf-8")),
    )
    result = run(inputs)
    data = assert_no_user_text(bug_report_bytes(inputs, result))
    assert data["analysis"]["format"] == "markdown"
    statuses = {r["cells"].get("S") for r in data["analysis"]["rows"]}
    assert statuses <= {"Aligned", "Partial", "Misaligned", "Not addressed", None}


@pytest.mark.parametrize("use_case", DEMO_USE_CASES)
def test_examples_use_only_csf_verifys_own_words(use_case: str) -> None:
    """The fictional examples hold realistic text: none of it may reach the bug report."""
    inputs = example_inputs(use_case)
    result = run(inputs)
    data = assert_no_user_text(bug_report_bytes(inputs, result))
    assert len(data["result"]["findings"]) == result.report.summary.total > 0


def test_same_run_gives_the_same_bytes() -> None:
    inputs = example_inputs("uc3")
    assert bug_report_bytes(inputs, run(inputs)) == bug_report_bytes(inputs, run(inputs))


def test_unreadable_input_gives_the_error_and_where_but_not_its_message(tmp_path: Path) -> None:
    bad = InputFile(name=f"{SECRET}.xlsx", data=b"Zorblax: not a workbook")
    inputs = RunInputs(analysis=bad, use_case="uc2")
    with pytest.raises(ValueError, match="workbook") as info:
        run(inputs)
    data = assert_no_user_text(bug_report_bytes(inputs, None, info.value))
    error = data["error"]
    assert error["type"] == "csf_verify.loaders.tabular.TableError"
    assert error["code"] == "TableError at loaders/tabular.py:_read_xlsx"
    assert error["caused_by"] == ["zipfile.BadZipFile"]
    assert all(f["file"].startswith("csf_verify/") for f in error["where"])
    assert data["inputs"] == [{"bytes": len(bad.data), "role": "analysis", "type": ".xlsx"}]


# --- the redactor on its own -------------------------------------------------------------


def _redactor() -> Redactor:
    profile = resolve(["csf-2.0", baseline_profile_id("uc2")])
    return Redactor.for_profile(profile, {"zbx": r"(?P<id>\bZBX-[0-9]+)"})


def test_text_pieces() -> None:
    red = _redactor()
    assert red.text("") == ""
    assert red.text("Undetermined") == "Undetermined"
    assert red.text("Not applicable - Zorblax is out of scope") == (
        "Not applicable - <text, 23 chars, 5 words>"
    )
    assert red.text("Zorblax [POL-03 §4.2; RR-07].") == (
        "<text, 7 chars, 1 word> [<cite:policy AAA-99 §9.9>; <cite:risk AA-99>]."
    )
    assert red.outcome_id("ID.IM-P1") == "ID.IM-P1"
    assert red.outcome_id("Zorblax-1") == "Aaaaaaa-9"
    assert red.outcome_id("Zorblax Quillfeather") == "<text, 20 chars, 2 words>"
    assert red.sheet("Source register") == "Source register"
    assert red.sheet("Zorblax") == red.sheet("Zorblax") == "<sheet 1>"
    assert red.sheet("Quillfeather") == "<sheet 2>"
    assert placeholder("one") == "<text, 3 chars, 1 word>"
    assert mask("HCB-CBS-AC-04 §3.2ü") == "AAA-AAA-AA-99 §9.9a"


def test_random_cells_leak_nothing() -> None:
    """Cells built at random from private words, public status words, citations and
    punctuation: no private word comes through, whatever the mix."""
    red = _redactor()
    rng = random.Random(1353)
    public = [*red.vocab[:40], "Gap", "Partial", "Strength", "(documented process; not observed)"]
    citations = ["POL-03 §4.2", "RR-07", "INT-CISO", "ZBX-99", "POL-A1-B2"]
    private = [*CANARIES, "Zorblax-Quill", "zorblax.co", "§Vantorian", "GV.Zorblax"]
    joints = [" ", " — ", ": ", "; ", ", ", " [", "] ", "(", ") ", ".", "-", "|", "\n"]
    for _ in range(3000):
        parts = []
        for _ in range(rng.randint(1, 8)):
            pool = rng.choice([public, citations, private, private])
            parts.append(rng.choice(pool))
            parts.append(rng.choice(joints))
        cell = "".join(parts)
        for shown in (red.text(cell), red.outcome_id(cell) or "", red.id_cell(cell)):
            assert not CANARY_RE.search(shown), (cell, shown)
            for w in re.findall(r"[A-Za-z]{3,}", shown):
                assert w.lower() in PUBLIC or not set(w) - {"A", "a"}, (cell, shown)


# --- command line and browser page -------------------------------------------------------


def test_cli_writes_the_bug_report_only_when_asked(tmp_path: Path) -> None:
    folder = copy_examples(tmp_path / "ex")
    args = ["check", *check_args("uc2", folder), "--format", "json", "--fail-on", "none"]
    runner = CliRunner()
    plain = runner.invoke(app, [*args, "--out", str(tmp_path / "a")])
    assert plain.exit_code == 0 and not (tmp_path / "a" / FILE_NAME).exists()
    asked = runner.invoke(app, [*args, "--out", str(tmp_path / "b"), "--report-bug"])
    assert asked.exit_code == 0, asked.output
    assert f"Wrote {tmp_path / 'b' / FILE_NAME}" in asked.output
    assert_no_user_text((tmp_path / "b" / FILE_NAME).read_bytes())


def test_cli_writes_the_bug_report_when_the_check_stops(tmp_path: Path) -> None:
    bad = tmp_path / "zorblax.xlsx"
    bad.write_bytes(b"not a workbook")
    runner = CliRunner()
    plain = runner.invoke(app, ["check", str(bad), "--out", str(tmp_path / "a")])
    assert plain.exit_code == 2 and "--report-bug" in plain.output
    result = runner.invoke(app, ["check", str(bad), "--out", str(tmp_path / "b"), "--report-bug"])
    assert result.exit_code == 2
    data = assert_no_user_text((tmp_path / "b" / FILE_NAME).read_bytes())
    assert data["error"]["code"] == "TableError at loaders/tabular.py:_read_xlsx"


def test_cli_writes_the_bug_report_on_an_internal_error(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    def broken(inputs: RunInputs) -> None:
        raise RuntimeError(f"{SECRET} broke it")

    monkeypatch.setattr("csf_verify.cli.run", broken)
    analysis = EXAMPLE / "analysis-uc2.xlsx"
    out = tmp_path / "out"
    result = CliRunner().invoke(app, ["check", str(analysis), "--out", str(out), "--report-bug"])
    assert isinstance(result.exception, RuntimeError)
    data = assert_no_user_text((out / FILE_NAME).read_bytes())
    # Frames outside csf-verify (here, the test's) are left out: their paths are the user's.
    assert data["error"]["code"] == "RuntimeError at cli.py:_run_or_explain"


def _request(tmp_path: Path, name: str, data: bytes) -> str:
    path = tmp_path / "in" / name
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(data)
    return json.dumps(
        {"use_case": "uc2", "files": {"analysis": [{"name": name, "path": str(path)}]}}
    )


def test_browser_check_offers_the_bug_report(tmp_path: Path) -> None:
    analysis = (EXAMPLE / "analysis-uc2.xlsx").read_bytes()
    ok = json.loads(
        browser.check(_request(tmp_path, "zorblax.xlsx", analysis), str(tmp_path / "o"))
    )
    assert ok["ok"] and ok["bug_report"]["name"] == FILE_NAME
    assert FILE_NAME not in {o["name"] for o in ok["outputs"]}
    assert_no_user_text(Path(ok["bug_report"]["path"]).read_bytes())

    bad = json.loads(browser.check(_request(tmp_path, "zorblax.xlsx", b"x"), str(tmp_path / "o")))
    assert not bad["ok"] and bad["bug_report"]["name"] == FILE_NAME
    data = assert_no_user_text(Path(bad["bug_report"]["path"]).read_bytes())
    assert data["error"]["type"].endswith("TableError")


def test_privacy_doc_and_issue_template_mention_the_bug_report() -> None:
    privacy = (ROOT / "docs" / "PRIVACY.md").read_text("utf-8")
    assert "--report-bug" in privacy
    template = (ROOT / ".github" / "ISSUE_TEMPLATE" / "bug-report.yml").read_text("utf-8")
    assert "bug-report.json" in template and "rule" in template.lower()
