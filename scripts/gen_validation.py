"""Generate docs/validation.md: how each rule, report requirement and privacy promise is tested.

Everything on the page is derived from the repository (profiles, golden example reports, test
docstrings and the product spec), and a test fails when the page is stale.

Usage: uv run python scripts/gen_validation.py
"""

from __future__ import annotations

import ast
import json
import re
from collections import defaultdict
from pathlib import Path

from csf_verify.engine import RunInputs, run
from csf_verify.loaders import InputFile
from csf_verify.profiles import Profile, RuleSpec, available_profiles, load_profile

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "docs" / "validation.md"
EX = "examples/device-lifecycle"
EXAMPLES = {  # golden findings of the planted-mistake examples, by use case
    "uc1": (f"{EX}/uc1/expected/findings.json", f"{EX}/uc1/README.md", "UC1 example"),
    "uc2": (f"{EX}/expected/findings.json", f"{EX}/README.md", "UC2 example"),
    "uc3": (f"{EX}/uc3/expected/findings.json", f"{EX}/uc3/README.md", "UC3 example"),
}
TEMPLATE = (
    ROOT / "reference" / "nist-sp1353-ipd" / "CSF 2.0 Organizational Profile Template_v1.0.xlsx"
)
CRITERION = re.compile(r"^\| (R\d+) \| (.+?) \| (.+?) \|$")
DOC_TAG = re.compile(r"^(R\d+(?:, R\d+)*)\b")


# Rules no example triggers, and the test that builds the input that does.
FIXTURES = {
    "csf-2.0.core.text-verbatim": "tests/test_golden.py",
    "sp1353-ipd.uc2.cited-section-exists": "tests/test_golden.py",
    "sp1353-ipd.uc2.citation-scheme": "tests/test_golden.py",
}


def _cell(text: str) -> str:
    return " ".join(text.replace("|", "\\|").split())


def _short(text: str, limit: int = 140) -> str:
    text = " ".join(text.split())
    return text if len(text) <= limit else text[: limit - 1].rstrip() + "…"


REPO = "https://github.com/henriquebianco-hub/csf-verify/blob/main/"


def _link(path: str, label: str | None = None) -> str:
    """Files outside docs/ link to GitHub, so the links work on the docs site too."""
    return f"[{label or path}]({REPO}{path})"


def _example_hits() -> dict[str, list[str]]:
    """rule ID -> short descriptions of where it fires in the planted examples."""
    hits: dict[str, list[str]] = defaultdict(list)
    for findings, _readme, name in EXAMPLES.values():
        data = json.loads((ROOT / findings).read_text("utf-8"))
        for f in data["findings"]:
            loc = f["location"]
            where = loc.get("outcome_id") or loc.get("sheet") or "analysis"
            cell = loc.get("cell") or ""
            hits[f["rule_id"]].append(f"{name}, {where}{' ' + cell if cell else ''}")
    # Rules about missing parts of the response fire on NIST's blank template instead, or for
    # Use Case 1 (a written report) on an empty report.
    for use_case in EXAMPLES:
        if use_case == "uc1":
            analysis, label = InputFile("empty.md", b"# Nothing here\n"), "an empty report"
        else:
            analysis, label = InputFile.from_path(TEMPLATE), "NIST's blank template"
        blank = run(RunInputs(analysis=analysis, use_case=use_case))
        for f in blank.report.findings:
            if f.rule_id not in hits:
                hits[f.rule_id].append(label)
    return hits


def _tests_by_tag() -> dict[str, list[str]]:
    """'R5' or 'privacy' -> test functions whose docstring starts with that tag."""
    tagged: dict[str, list[str]] = defaultdict(list)
    for path in sorted((ROOT / "tests").rglob("test_*.py")):
        rel = path.relative_to(ROOT).as_posix()
        tree = ast.parse(path.read_text("utf-8"))
        for node in tree.body:
            if not isinstance(node, ast.FunctionDef) or not node.name.startswith("test_"):
                continue
            doc = ast.get_docstring(node) or ""
            ref = f"`{node.name}` in {_link(rel, path.name)}"
            match = DOC_TAG.match(doc)
            if match:
                for tag in match.group(1).split(", "):
                    tagged[tag].append(ref)
            if doc.startswith("PRIVACY.md"):
                tagged["privacy"].append(f"{_cell(doc.split(':', 1)[1].strip())} ({ref})")
    return tagged


def _rule_rows(p: Profile, hits: dict[str, list[str]]) -> list[str]:
    abbreviated = p.id.startswith("sp1353-ipd-abbreviated.")
    rows = [
        "| Rule | Severity | Source and quote | Where it fires | Tests |",
        "| --- | --- | --- | --- | --- |",
    ]
    for r in p.rules:
        anchor = r.id.replace(".", "")
        rule = f"[`{r.id}`](rules/{p.id}.md#{anchor})<br>{_cell(r.title)}"
        quote = f"{_cell(r.source.locator)}: “{_cell(_short(r.source.quote))}”"
        if abbreviated:
            fixture = "tests/test_uc1.py" if p.use_case == "uc1" else "tests/test_abbreviated.py"
            caught = "Fixture in " + _link(fixture, fixture.rsplit("/", 1)[-1])
        elif hits.get(r.id):
            first = hits[r.id][:2]
            more = len(hits[r.id]) - len(first)
            caught = "; ".join(first) + (f"; and {more} more" if more else "")
        else:
            fixture = FIXTURES.get(r.id, "tests/test_uc1.py")
            caught = "Fixture in " + _link(fixture, fixture.rsplit("/", 1)[-1])
        unit = f"tests/checks/test_{r.check}.py"
        tests = f"{_link(unit, f'{r.check} unit tests')}"
        rows.append(f"| {rule} | {r.severity} | {quote} | {_cell(caught)} | {tests} |")
    return rows


def page() -> str:
    hits = _example_hits()
    tagged = _tests_by_tag()
    profiles = [load_profile(pid) for pid in available_profiles()]
    n_rules = sum(len(p.rules) for p in profiles)

    def other_doc(p: Profile, r: RuleSpec) -> bool:
        return bool(r.source.document) and r.source.document != p.source.document

    n_unquoted = sum(1 for p in profiles for r in p.rules if not r.source.quote)
    n_pdf = sum(1 for p in profiles for r in p.rules if r.source.quote and other_doc(p, r))
    n_checked = sum(1 for p in profiles if p.source.file for r in p.rules if not other_doc(p, r))
    n_ext = sum(1 for p in profiles for r in p.rules if (r.layer or p.layer) == "extension")
    out = [
        "# How csf-verify is validated",
        "",
        "<!-- Generated by scripts/gen_validation.py. Do not edit; a test fails when stale. -->",
        "",
        "csf-verify is only useful if its findings can be trusted. This page shows, for every rule",
        "and every promise the tool makes, where it comes from and which test proves it. Every",
        "test runs on each change, on Python 3.11, 3.12 and 3.13, and in a real browser for the",
        "report.",
        "",
        "## At a glance",
        "",
        f"- **{n_rules} rules** in {len(profiles)} profiles. {n_checked} quote a pinned NIST",
        "  prompt file, and a test checks each of those quotes word for word against that file",
        "  (`test_every_quote_appears_in_the_reference_file` in",
        f"  {_link('tests/test_profiles.py', 'test_profiles.py')}), whose SHA-256 values are also",
        "  checked; the test confirms the quote is in the file, not that it sits at the stated",
        f"  locator. {n_pdf} quote the SP 1353 PDF, which is not pinned, so their quotes are not",
        f"  machine-checked. {n_unquoted} (the CSF Core ID and text checks) have no quote, because",
        "  they compare against the Core itself.",
        f"- **{n_ext} rules are labeled extension** (Extension, not NIST guidance): their method",
        "  is csf-verify's own, though they sit in a baseline profile.",
        "- **Planted-mistake examples** for Use Cases 1, 2 and 3: fictional analyses with known",
        "  mistakes. Tests assert that every rule fires and that each planted mistake is caught",
        "  by the rule listed in the example's README, and nothing else.",
        "- **Clean examples:** the same analyses with every mistake corrected. Tests assert zero",
        "  findings and that no check was skipped.",
        "- **Golden reports:** the expected output of every example is stored in the repository,",
        "  and the tests require byte-identical results, so any change in behavior is visible.",
        "- **Unit tests** for every check type, with passing and failing cases.",
        "- **Report requirements** R1 to R15 and the **privacy promises**, each tied to a test",
        "  (tables below).",
        "",
        "## Reference material",
        "",
        "| Material | Where |",
        "| --- | --- |",
        "| NIST CSF 2.0 Organizational Profile template (the layout analyses use) | "
        "[NIST CSF 2.0 Profiles page](https://www.nist.gov/cyberframework/csf-20-profiles); "
        "pinned copy in "
        + _link("reference/nist-sp1353-ipd/README.md", "reference/nist-sp1353-ipd")
        + " |",
        "| NIST SP 1353 IPD full and abbreviated prompts, with SHA-256 | "
        "[NIST SP 1353 IPD](https://csrc.nist.gov/pubs/sp/1353/ipd); pinned copies in "
        + _link("reference/nist-sp1353-ipd/README.md", "reference/nist-sp1353-ipd")
        + " |",
        "| NIST's fictional Halverston Community Bank documents | "
        + _link("examples/nist-sp1353-halverston/NOTICE.md", "examples/nist-sp1353-halverston")
        + " |",
        "",
        "## Example documents",
        "",
        "| Example | Analysis | Expected reports | What it shows |",
        "| --- | --- | --- | --- |",
        f"| Use Case 1, planted mistakes | "
        f"{_link(f'{EX}/uc1/analysis-uc1.docx', 'analysis-uc1.docx')} | "
        f"{_link(f'{EX}/uc1/expected/report.md', 'uc1/expected/')} | Each mistake and the rule "
        f"that catches it: {_link(f'{EX}/uc1/README.md', 'README')} |",
        f"| Use Case 2, planted mistakes | {_link(f'{EX}/analysis-uc2.xlsx', 'analysis-uc2.xlsx')}"
        f" | {_link(f'{EX}/expected/report.md', 'expected/')} | Each mistake and the rule that "
        f"catches it: {_link(f'{EX}/README.md', 'README')} |",
        f"| Use Case 3, planted mistakes | "
        f"{_link(f'{EX}/uc3/analysis-uc3.xlsx', 'analysis-uc3.xlsx')} | "
        f"{_link(f'{EX}/uc3/expected/report.md', 'uc3/expected/')} | Each mistake and the rule "
        f"that catches it: {_link(f'{EX}/uc3/README.md', 'README')} |",
        f"| Use Case 1, clean | "
        f"{_link(f'{EX}/clean/analysis-uc1-clean.docx', 'analysis-uc1-clean.docx')} and "
        f"{_link(f'{EX}/clean/analysis-uc1-clean.md', 'the same in Markdown')} | "
        f"{_link(f'{EX}/clean/expected-uc1/report.md', 'clean/expected-uc1/')} | Zero findings, "
        "every check run, in Word and in Markdown |",
        f"| Use Case 2, clean | "
        f"{_link(f'{EX}/clean/analysis-uc2-clean.xlsx', 'analysis-uc2-clean.xlsx')} | "
        f"{_link(f'{EX}/clean/expected-uc2/report.md', 'clean/expected-uc2/')} | Zero findings, "
        "every check run |",
        f"| Use Case 3, clean | "
        f"{_link(f'{EX}/clean/analysis-uc3-clean.xlsx', 'analysis-uc3-clean.xlsx')} | "
        f"{_link(f'{EX}/clean/expected-uc3/report.md', 'clean/expected-uc3/')} | Zero findings, "
        "every check run |",
        "",
        "## Every rule",
        "",
        "Each rule links to its entry in the [rule reference](rules/index.md). “Where it fires”",
        "names the planted mistake (outcome and cell) that triggers it; rules about a missing part",
        "of the response fire on NIST's blank template (Use Cases 2 and 3) or an empty report",
        "(Use Case 1). The clean examples pass every rule of their use case.",
    ]
    for p in profiles:
        out += ["", f"### {p.title}", "", f"Profile `{p.id}` {p.version}.", ""]
        out += _rule_rows(p, hits)

    out += [
        "",
        "## Report requirements",
        "",
        "The product spec sets acceptance criteria for the HTML report. Each is checked by these",
        "tests.",
        "",
        "| # | Requirement | Tests |",
        "| --- | --- | --- |",
    ]
    spec = (ROOT / "docs" / "product-spec.md").read_text("utf-8").splitlines()
    for line in spec:
        m = CRITERION.match(line)
        if m and m.group(1) != "#":
            tests = "<br>".join(tagged.get(m.group(1), [])) or "—"
            out.append(f"| {m.group(1)} | {m.group(2)} | {tests} |")

    out += [
        "",
        "## Privacy promises",
        "",
        "The [privacy page](PRIVACY.md) makes promises that these tests enforce.",
        "",
    ]
    out += [f"- {item}" for item in tagged.get("privacy", [])]
    return "\n".join(out) + "\n"


def main() -> None:
    OUT.write_text(page(), encoding="utf-8")
    print(f"wrote {OUT.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
