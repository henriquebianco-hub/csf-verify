# CLAUDE.md

Guidance for Claude Code when working in this repository.

## What this project is

`csf-verify` checks AI-generated NIST CSF 2.0 analyses (made by any AI tool, following one of the
three use cases in NIST SP 1353) against:

1. checks derived from that use case's NIST prompts (SP 1353 is a draft guide with prompts, not
   rules: never call the checks "NIST's rules" in user-facing text),
2. the official CSF 2.0 Core, and
3. the organization's own sources and system of record.

It produces a report for the human reviewer ("qualified personnel" in SP 1353), an annotated copy
of the input spreadsheet, and machine-readable results (JSON, SARIF).

It verifies analyses. It never generates CSF analyses and never declares an organization
"compliant".

## Non-negotiable rules

- **Rules live in profiles, not code.** Anything that comes from a NIST document (status values,
  column letters, citation patterns, required sections) goes in a YAML profile under `profiles/`.
  Engine code in `src/csf_verify/checks/` implements generic check types only. If you find yourself
  writing a NIST-specific string in Python, stop and put it in a profile.
- **Every rule cites its source.** Each rule in a profile has a `source` with document, locator
  (page or section) and, where possible, a short quote. No source, no rule.
- **Baseline is NIST as written.** `profiles/sp1353-ipd/` follows the SP 1353 Initial Public Draft
  (2026-08-19) exactly, using NIST's full prompts from the supplemental ZIPs ("Use Case N - Full
  Prompt.txt"), which the PDF calls "a more comprehensive prompt". `profiles/sp1353-ipd-abbreviated/`
  holds the shorter slide-prompt rules from the PDF (pp. 4-6). Do not add rules to either from memory,
  from an extension profile, or from the project brief. Every rule's `source` names the file and section it
  came from and quotes it. Copies of the NIST files and their SHA256 values live in
  `reference/nist-sp1353-ipd/` (see that folder's README); check rules against them, not against
  summaries.
- **Organization specifics stay out of the baseline.** NIST's prompts mention the fictional bank's
  citation keys (`HCB-CBS-AC-04`, `HB AU-11`, `R-03`), source names and precedence rule. Those go in
  per-organization config (`csf-verify.org.yaml`), never in a baseline profile.
- **Extension is labeled.** The engine supports extension profiles (rules beyond NIST, such as an
  organization's own). None ships with the project; the planned public-comment profile was dropped
  in v0.2 because NIST has not ruled on those comments. Any extension finding carries
  `layer: extension`, and all user-facing text calls it "Extension, not NIST guidance". A rule
  whose method is csf-verify's own (the `records-agree` system-of-record comparisons) may sit
  in a baseline profile but sets `layer: extension` on the rule itself (since v1.0.1).
- **Deterministic first.** All checks must work with no network and no AI. The AI layer
  (`src/csf_verify/ai/`) is optional, off by default, produces `layer: ai-advisory` findings only,
  and never changes or removes a deterministic finding.
- **No provider lock-in.** Only `src/csf_verify/ai/adapters/` may talk to a model provider, over
  plain HTTP(S) with the standard library (urllib). No provider SDK as a dependency. Tests use a fake `Judge`; never
  call a live model in tests or CI.
- **Deterministic output.** Same inputs and profile versions must give byte-identical JSON
  (sorted keys, stable ordering of findings, no timestamps inside findings; run metadata lives in
  its own block).
- **Never modify user inputs.** Annotated spreadsheets are written as new files.
- **The HTML report is a core feature, offline and self-contained.** Since v0.1, `report.html` is
  one file with all CSS, JavaScript, SVG charts and data inlined. No CDN, web font, external image
  or framework, and no network request when it opens (a Content Security Policy in the file
  enforces this). It must read fully with JavaScript off; the script (plain JS, no build step) only
  adds filtering, sorting, search and drill-down. Charts are SVG drawn in Python. All analysis and
  source text is untrusted: autoescape on, `textContent` only, never `innerHTML`. The renderer is a
  pure function of the findings so the browser build reuses it. Acceptance criteria are in `docs/product-spec.md`
  (R1-R13 from v0.1, R14-R15 from v0.2); a change that breaks one is a bug. No AI-generated UI.
  No third-party JS, CSS or fonts in the report (see "Open-source components for the report" in
  `docs/technical-design.md`); anything ever inlined must be MIT/BSD/Apache-2.0, pinned with SHA256,
  with its license text embedded in the report.
- **The browser page runs the same code.** `src/csf_verify/web/` is a static page that runs the
  package under Pyodide (Python compiled to WebAssembly) in a Web Worker; `csf_verify/browser.py`
  is its entry point. Code the checks and reports import must stay pure Python or ship with
  Pyodide (`web.PYODIDE_PACKAGES`), so no Typer, RapidFuzz or other compiled dependency outside
  `cli.py` (a test enforces this). Files the user picks never leave the tab; the page itself loads
  nothing from the internet, and only the worker may fetch Pyodide (pinned version, from
  cdn.jsdelivr.net or `--pyodide-dir`). Same plain-JS, `textContent`-only rules as the report.
- **Data hygiene.** Only public information and synthetic data. No employer code, data, documents
  or confidential information, ever. Example content is fictional. From endoflife.date use dates
  only, not its product descriptions (those are CC BY-SA from Wikipedia).

## Layout

```
src/csf_verify/
  cli.py            Typer CLI (the only module that imports Typer)
  examples.py       built-in example inputs (demo, tests, browser page)
  outputs.py        render a report into its output files as bytes (CLI and browser)
  browser.py        entry point the browser page calls under Pyodide
  fuzzy.py          pure-Python similarity scores (same as RapidFuzz's ratio/token_set_ratio)
  web/              browser page: static/ (index.html, app.js, worker.js, app.css), build_site,
                    bundle zip, server.py for `csf-verify ui` (127.0.0.1 only)
  models.py         Pydantic models: Analysis, Row, Citation, Source, Record, Finding
  core/             CSF 2.0 Core loader + vendored CPRT JSON snapshot (with SHA256 + export date)
  loaders/          xlsx/csv tables, UC1 reports (document.py: docx/md into sections and Category
                    rows), sources (md/txt/csv/xlsx/docx/pdf), source register, system of record
  checks/           one module per check type; registered by name in checks/registry.py
  profiles/         profile loading, schema validation, extends/override merge
  ai/               Judge protocol, adapters/ (openai_compat, anthropic), cache, prompts/
  report/           json, sarif, markdown, html, xlsx_annotate
    html/           report.html.j2, report.css, report.js, charts.py (SVG); inlined at render
profiles/           csf-2.0/, sp1353-ipd/, sp1353-ipd-abbreviated/
reference/          pinned copies of source documents (NIST prompts, template, CSF 2.0 export) with SHA256
schemas/            profile.schema.json, findings.schema.json
examples/device-lifecycle/   synthetic org, sources, register, inventory, AI analysis, expected/
  uc1/                       UC1 report (.docx), org config (citation keys), expected/
  uc3/                       UC3 analysis, requirements, org config (citation keys), expected/
  clean/                     every example with its mistakes corrected (zero findings)
tests/              unit tests per check type, profile tests, golden tests on examples
docs/               docs site (Zensical, zensical.toml); docs/rules/ and docs/validation.md are
                    generated, do not hand-edit. Links to files outside docs/ use GitHub URLs
```

## Commands

```bash
uv sync                                   # install with dev deps
uv run pytest                             # all tests
uv run pytest tests/checks/test_citation_required.py   # one file
uv run ruff check . && uv run ruff format --check .
uv run mypy src
uv run csf-verify demo                    # run on the example pack (UC2)
uv run csf-verify demo --use-case uc3     # run on the UC3 example (examples/device-lifecycle/uc3)
uv run csf-verify demo --use-case uc1     # run on the UC1 example (a Word report)
uv run csf-verify check examples/device-lifecycle/analysis-uc2.xlsx --use-case uc2 \
  --sources examples/device-lifecycle/sources --register examples/device-lifecycle/register.csv \
  --records examples/device-lifecycle/inventory.csv --out /tmp/report
uv run csf-verify report /tmp/report/findings.json --out /tmp/report   # re-render reports
uv run pytest tests/report tests/web -m browser   # browser tests (Playwright; the report tests
                                          # block the network, the web page tests fetch Pyodide)
uv pip install mutmut && .venv/bin/mutmut run --max-children 2  # optional mutation session (slow)
uv run csf-verify ui                      # open the browser page (served on 127.0.0.1)
uv run python scripts/fetch_pyodide.py    # download Pyodide for `csf-verify ui --pyodide-dir pyodide`
                                          # (CSFV_CHROMIUM=/path/to/chrome uses a local Chromium)
uv run python scripts/update_golden.py    # rewrite every example's expected/ (deliberate changes only)
uv run python scripts/build_core.py       # rebuild the Core snapshot from reference/nist-csf-2.0/
uv run python scripts/make_device_lifecycle_uc3.py   # regenerate the UC3 example workbook
uv run python scripts/make_device_lifecycle_uc1.py   # regenerate the UC1 example report (--clean too)
uv run python scripts/gen_schemas.py      # regenerate schemas/ from the models
uv run python scripts/gen_rule_docs.py    # regenerate docs/rules/ from profiles
uv run python scripts/gen_validation.py   # regenerate docs/validation.md (rules, tests, examples)
uv run zensical serve                     # preview the docs site at http://localhost:8000
uv run zensical build --strict            # build it into site/ (CI does this)
uv run python scripts/make_device_lifecycle_analysis.py --clean   # regenerate the clean UC2 example
```

Before declaring work done: tests, ruff, and mypy pass, and if profiles changed, the rule docs and
`docs/validation.md` are regenerated and golden files updated deliberately (never just to make a
test pass; explain the change in the commit message). If the report or the web page changed, the
browser tests pass too.

## How to add things

**A new rule that fits an existing check type:** edit the profile YAML only. Add `id`
(`<profile>.<usecase>.<slug>`), `check`, `params`, `severity`, `source`. Add a fixture under
`tests/fixtures/` that triggers it and one that passes. Regenerate rule docs.

**A new check type:** add `src/csf_verify/checks/<name>.py` with a pure function
`(context: CheckContext, params: dict) -> list[Finding]`, register it, document its params in the
profile schema, add passing and failing tests. Keep it generic; NIST specifics go in params.

**A new AI provider:** add an adapter in `ai/adapters/` implementing `Judge`. No changes outside
`ai/`.

**A new NIST version (e.g. SP 1353 final):** add a new profile directory (`sp1353-final/`) rather
than editing `sp1353-ipd/`. Switch the default in config. Keep the IPD profile for analyses made
under the draft.

## Style

- Python 3.11+, type hints everywhere, mypy strict on `src/`.
- Small pure functions; I/O only in loaders, CLI and reporters.
- Finding messages are short, neutral and specific: what the row says, which rule, why it fails.
  No "non-compliant" language.
- User-facing docs are written for compliance practitioners, not developers: plain English,
  short sentences, examples first.
- Commit messages: imperative mood, one logical change per commit.

## Rules confirmed against NIST's full prompts (Dec 2, 2026)

Short reference; the profiles are authoritative.

- **UC1:** six GV categories exactly (GV.OC, GV.RM, GV.RR, GV.PO, GV.OV, GV.SC), in that order.
  Status Aligned / Partial / Misaligned / Not addressed, judged on *internal consistency across the
  artifacts*, not alignment to CSF. Every evidentiary claim cites document + locator. Six required
  sections plus a status matrix with legend. No maturity scoring, tiering, benchmarking or
  remediation advice. The answer is a .docx: csf-verify reads it (or Markdown) by headings, one
  subsection per Category ID with a `Status:` line; rows use columns S (status) and E (evidence).
- **UC2:** part 1 source register with POL-xx / RR-xx / INT-xx IDs; all 106 Subcategories in
  template order; G and H never blank, each <= 40 words; H prefix Strength / Partial / Gap /
  Undetermined; "(documented process; not observed)" marker; "Not applicable - [reason]" for
  out-of-scope; "An uncited assertion is a fabrication."; the risk register evidences practice only
  where it describes implemented treatment, and "An open risk item corroborates a gap, not a
  control."; Assumptions table lists every Undetermined and not-observed row; part 4 self-check
  (106 rows, G/H filled, citations resolve, no duplicates).
- **UC3:** all 134 rows; populate C, D, L, M, N, O, P, Q only; N states Addressed / Partially
  addressed / Not addressed, extensions prefixed "Best practice applied:" with the standard named;
  N imperative, <= 55 words, no citations; O <= 40 words; P role titles only; all citations in Q,
  ordered requirements, Handbook, register; L Mandatory / High / Medium / Low with a Mandatory
  floor; M (1-4) only on Function and Category rows; Assumptions sheet with sections (a)-(e).
- **Abbreviated vs full differences:** UC2 prefixes (no Undetermined in abbreviated), UC3 citation
  placement (inline in N in abbreviated), UC3 notes ((a)-(c) in abbreviated).

## Open items (check before building on them)

- None open. (Dec 11: the CPRT JSON export URL is confirmed; see `reference/nist-csf-2.0/`.)

## Decided

- Dec 3: axe-playwright-python 0.1.10 is MIT (license file checked); dev-only, never shipped.
- Dec 3 (v0.1 build): no wall-clock timestamp anywhere by default, so reports are byte-identical
  out of the box; `SOURCE_DATE_EPOCH`, if set, is recorded in the run block. Finding details are
  always-visible `<article>` elements (not `<details>`) so print and JavaScript-off show them all.

- Name `csf-verify`; license Apache-2.0.
- Delivery: Python CLI and library first; from v0.5 a browser build runs the same package via
  Pyodide, fully client-side, served locally by `csf-verify ui` and on GitHub Pages once the repo
  is public (since v1.0). No hosted service. So: keep the engine pure Python
  (no native extensions Pyodide lacks), keep file and network I/O out of `checks/`, and make every
  loader accept bytes as well as a path.
- Baseline = NIST full prompts; abbreviated slide prompts = `sp1353-ipd-abbreviated`.
- Dec 3: interactive, self-contained HTML report is a v0.1 requirement (spec criteria R1-R13;
  R14 speed and R15 dark theme in v0.2). Outcome map is the main chart, per-Function bars the summary.
  Fixed templates and inline SVG; AI-generated UI frameworks such as OpenUI were set aside because
  they add a model call, cost and non-reproducible output.
- NIST's fictional Halverston Community Bank files ship as a second example in
  `examples/nist-sp1353-halverston/`, unmodified, with NIST's README and checksums and a NOTICE
  that credits them as NIST's official SP 1353 IPD example material and links to
  https://csrc.nist.gov/pubs/sp/1353/ipd. They are not covered by the Apache-2.0 grant; never edit
  them or present them as this project's work. Generated reports on them must say the input is NIST's.
