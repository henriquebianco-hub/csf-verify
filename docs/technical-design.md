# csf-verify: technical design

*Draft, December 2, 2026. Implements [product-spec.md](product-spec.md) as decided: Python library
and CLI first (browser build in v0.5), UC2 first, NIST's full prompts as the baseline, rules in
versioned YAML profiles, deterministic checks with an optional AI layer, and an interactive,
self-contained HTML report from v0.1 (updated December 3, 2026).*

## Pipeline

A run is a straight, pure pipeline: same inputs and profile versions give byte-identical
deterministic output. One exception across platforms: the annotated workbook is a ZIP file, and
Python's zlib differs on Windows, so its compressed bytes can differ there while every entry and
timestamp is identical (the golden tests compare it entry by entry).

1. **Load** the CSF 2.0 Core snapshot, the selected profiles, the analysis file, the source register
   and sources, and the system of record.
2. **Normalize** each input into typed models (`Analysis`, `Row`, `Citation`, `Source`, `Record`).
   Column positions and citation patterns come from the profile, not from code.
3. **Check** by running every enabled rule; each rule is a check type plus parameters from the
   profile and returns zero or more `Finding`s.
4. **AI layer (optional)** runs only with `--ai` and a configured model; it adds advisory findings
   and never edits or removes deterministic ones.
5. **Report** by writing the reviewer summary (HTML, Markdown), annotated XLSX, JSON and SARIF from
   the same list of findings.

CLI sketch:

```bash
csf-verify check analysis.xlsx --use-case uc2 --sources sources/ --register register.csv \
  --records inventory.csv --out report/ [--profile <extension>] \
  [--prompt-variant abbreviated] [--ai]
csf-verify demo
csf-verify report findings.json --out report/   # re-render reports from saved findings
csf-verify core update --from <file>
csf-verify profiles list
csf-verify rules explain <rule-id>
```

## Repository layout

```text
csf-verify/
  src/csf_verify/
    cli.py              # Typer entry point
    models.py           # Pydantic models: Analysis, Row, Citation, Source, Record, Finding
    core/               # CSF 2.0 Core loader + vendored snapshot (data/csf-2.0.json, SHA256, version)
    loaders/            # xlsx_csv.py, sources.py (md/txt/docx/pdf), register.py, records.py
    checks/             # one module per check type; registry maps type name -> function
    profiles/           # loader, schema, inheritance/merge
    ai/                 # Judge protocol, adapters/ (openai_compat, anthropic), cache, prompts/
    report/             # json.py, sarif.py, html.py, markdown.py, xlsx_annotate.py
      html/             # report.html.j2, report.css, report.js, charts.py (SVG); inlined at render
  profiles/
    csf-2.0/profile.yaml
    sp1353-ipd/{uc1,uc2,uc3}.yaml              # full prompts (default)
    sp1353-ipd-abbreviated/{uc1,uc2,uc3}.yaml  # slide prompts
  reference/nist-sp1353-ipd/   # pinned NIST prompts and template, with SHA256
  schemas/              # JSON Schemas: profile, findings report
  examples/
    device-lifecycle/   # synthetic org, sources, register, inventory, analysis-uc2.xlsx, expected/
    nist-sp1353-halverston/   # NIST's official example files, unmodified, with NOTICE
  tests/                # unit per check type, golden tests on examples, profile schema tests
  docs/                 # docs site (Zensical): user guide, rule reference and validation page
                        # (generated), privacy, security, contributing, code of conduct
  zensical.toml         # docs site configuration
  map/                  # system map for contributors and agents: what each part is, what a
                        # change hits; rules, commands and decisions in map/_shared/
  AGENTS.md  CLAUDE.md  README.md  LICENSE  NOTICE  CHANGELOG.md  pyproject.toml
```

The rule reference in `docs/rules/` is generated from the profiles, so the documentation can never
disagree with the rules.

## Data model and finding format

Every finding points to an exact location, names the rule and its source, and says which layer
produced it, so a reviewer can trust or dismiss it quickly.

| Model | Key fields |
| --- | --- |
| `Row` | `outcome_id`, `outcome_text`, `cells` (column letter to text), `citations`, `status`, sheet row number |
| `Citation` | raw text, parsed `kind` (requirement, risk, document, interview, best practice), `target_id`, cell where found |
| `Source` | `id` from the register, title, path, extracted text with page or section anchors |
| `Record` | system-of-record row: asset or control ID plus declared fields (model, OS, patch level, support end date, control status) |
| `Finding` | see example below |

```json
{
  "id": "3f9c2a71b0de",
  "rule_id": "sp1353-ipd.uc2.citation-required",
  "severity": "error",
  "layer": "baseline",
  "location": {"sheet": "Current and Target Profile", "row": 14, "column": "H", "outcome_id": "ID.AM-08"},
  "message": "Practice claim has no citation ID.",
  "evidence": "Strength — All devices receive monthly security patches.",
  "rule_source": {"document": "NIST SP 1353 ipd, Use Case 2 full prompt", "locator": "Evidence rules", "quote": "An uncited assertion is a fabrication."}
}
```

Severities are `error` (breaks a stated rule), `warning` (likely problem, needs a human look) and
`info`. Layers are `baseline`, `extension` and `ai-advisory`; every report shows the counts per layer
separately.

## Profiles and check types

A profile is YAML validated against `schemas/profile.schema.json`. It declares the table layout,
citation patterns, and a list of rules; each rule names a check type from the engine's registry. An
extension profile `extends` a baseline and can add, override or disable rules by ID; every override
is listed in the report.

The baseline follows NIST's full prompts from the supplemental ZIPs, each pinned by the ZIP's
SHA256. `sp1353-ipd-abbreviated` holds the shorter slide-prompt rules; they differ on the UC2
prefixes (no Undetermined), UC3 citation placement (inline in N instead of column Q) and the UC3
notes ((a)–(c) instead of (a)–(e)). `--prompt-variant abbreviated` selects it. Organization-specific
values in the prompts (citation keys, source names, the bank's precedence rule) go in a
per-organization config file (`csf-verify.org.yaml`), never in the baseline.

```yaml
id: sp1353-ipd.uc2
version: 0.1.0
layer: baseline
source:
  document: "NIST SP 1353 ipd, Use Case 2 - Full Prompt.txt"
  date: 2026-08-19
  url: "https://csrc.nist.gov/pubs/sp/1353/ipd"
  sha256: 56e12115f9020d9a81f57c13d1d4a0712ba697919c6bd42ff371e35851d51844   # UseCase2 ZIP
layout:
  template: csf-2.0-org-profile-v1.0
  outcome_id_column: A
  row_set: subcategories          # all 106, template order
  columns: {G: current_policies, H: current_practices}
citations:
  register_required: true
  patterns:                       # default keys; org config may override
    policy: '\bPOL-[A-Z0-9]+(?:\s*§[\d.]+)?'
    risk: '\bRR-\d+\b'
    interview: '\bINT-[A-Z0-9-]+\b'
rules:
  - id: sp1353-ipd.uc2.citation-required
    check: citation_required
    params: {columns: [G, H]}
    severity: error
    source: {locator: "Evidence rules", quote: "An uncited assertion is a fabrication."}
  - id: sp1353-ipd.uc2.h-prefix
    check: allowed_prefix
    params: {column: H, values: [Strength, Partial, Gap, Undetermined], separator: " — ", required: true}
    severity: error
    source: {locator: "Response, part 2", quote: "Format: \"<Prefix> — <1–2 sentences, ≤40 words>\""}
  - id: sp1353-ipd.uc2.no-blank
    check: cell_not_blank
    params: {columns: [G, H]}
    severity: error
    source: {locator: "Response, part 2", quote: "No cell may be blank. Use Undetermined rather than guessing."}
  - id: sp1353-ipd.uc2.open-risk-not-control
    check: risk_entry_as_evidence
    params: {column: H, open_statuses: [Open, In Progress], forbidden_prefixes: [Strength]}
    severity: error
    source: {locator: "Evidence rules", quote: "An open risk item corroborates a gap, not a control."}
```

Initial check types:

| Check type | What it does | Used by |
| --- | --- | --- |
| `core_id_valid`, `core_text_matches` | ID exists in the Core; outcome text matches (normalized, configurable threshold) | All |
| `row_set` | the declared row set (6 GV categories, 106 Subcategories, or all 134 rows) in order, nothing added, dropped, merged or duplicated | UC1, UC2, UC3 |
| `cell_not_blank`, `cell_blank` | presence where required; absence where forbidden (UC3 Tier on Subcategory rows) | UC2, UC3 |
| `allowed_values`, `allowed_prefix` | closed vocabularies: UC1 status, UC2 H prefix, UC3 epistemic state, C yes/no, L priority, M 1–4 | All |
| `word_limit` | G, H, O ≤ 40 words; N ≤ 55 words | UC2, UC3 |
| `starts_with_verb`, `role_titles_only` | N opens with an imperative verb; P is a comma-separated list of roles (heuristics, warnings) | UC3 |
| `citation_required`, `citation_resolves` | every claim cites; every key resolves to the AI's source register, the org's real source list, or the system of record | All |
| `no_citations_in`, `citation_order` | no keys inline in N; Q ordered requirements, Handbook, register | UC3 |
| `quote_in_source` | a quoted passage really appears in the cited source (fuzzy match) | All |
| `risk_entry_as_evidence` | an open risk register entry cited as evidence of a practice or a Strength | UC2 baseline |
| `priority_floor` | an outcome driven by a Mandatory requirement is not targeted below Mandatory | UC3 |
| `label_required` | Partially addressed / Not addressed rows that propose a target carry "Best practice applied:" and a named standard | UC3 |
| `section_present`, `cross_reference` | required sections exist (UC1 1–6, UC2 parts 1–4, UC3 notes a–e); every Undetermined or "not observed" row appears in the Assumptions table; best-practice rows appear in note (a) | All |
| `forbidden_terms` | maturity scores, tiers, benchmarks, remediation advice where the prompt forbids them (heuristic, warnings) | UC1, UC2 |
| `record_consistency` | declared comparisons against the system of record, e.g. a patch claim vs inventory patch levels and support end dates | All |

New rules that fit an existing check type need only YAML. A new check type is a small Python
function plus tests.

## Loaders

- **CSF 2.0 Core:** a JSON snapshot built by `scripts/build_core.py` from NIST's
  [CPRT](https://csrc.nist.gov/projects/cprt/data-formats) export of the CSF 2.0 dataset, pinned in
  `reference/nist-csf-2.0/` (its README gives the URL, date and SHA256) and stored in the package.
  It keeps the CSF 1.1 elements that CSF 2.0 withdrew, with NIST's reason, so the ID check can say
  where an outdated identifier went. Category order follows CSWP 29 Appendix A. Offline: nothing
  is downloaded at run time.
- **Analysis tables:** openpyxl for XLSX, the stdlib csv module for CSV. Column letters come from
  the profile layout; the header row is detected from the template's column names, so a title row
  above it is skipped. Merged cells and line breaks inside cells are handled explicitly, since AI
  tools produce both.
- **Sources:** Markdown and TXT read directly; DOCX via python-docx; PDF via pypdf, keeping page
  numbers as anchors. Scanned PDFs without text are reported, not OCRed.
- **Source register:** CSV with `id, title, path, type` (policy, requirement, risk register,
  evidence, interview). Without one, file names become IDs and a warning says so.
- **System of record:** CSV or XLSX with a column map in a small YAML file. A risk register is loaded
  as structured rows (ID, description, status, treatment) so status-aware rules can use it.

Two loader details come from the full prompts. UC2 asks the AI to emit its own source register
(part 1), so the loader parses that register from the output and checks it against the
organization's real source list: a register entry with no matching document is itself a finding. The
NIST Organizational Profile Template v1.0 is built in as a known layout (sheet "Current and Target
Profile", the header detected from its column names, columns A–S, 134 outcome rows of which 106 are
Subcategories), so users of the template need no column mapping.

Every loader accepts bytes as well as a path, so the browser build can reuse it.

Loader limits: a sheet may have at most 200,000 rows (a formatting-only cell far below the data is
rejected rather than read); a workbook with formula cells that have no cached value is rejected with
a clear error; and user-supplied patterns that nest a quantifier inside a quantified group, or
exceed 2,000 characters, are rejected when the config loads.

## AI-assisted layer

The engine depends only on a tiny protocol; providers are adapters, and nothing outside `ai/`
imports a provider SDK.

```python
class Judge(Protocol):
    def support(self, claim: str, passage: str, context: JudgeContext) -> Judgment: ...


@dataclass
class Judgment:
    verdict: Literal["supports", "partially_supports", "does_not_support", "unclear"]
    rationale: str
    model: str
    prompt_version: str
```

- **Adapters:** `openai_compat` (any OpenAI-compatible endpoint: Ollama, the default, at
  `localhost:11434`, LM Studio, llama.cpp, vLLM or a hosted service) and `anthropic` (Messages API,
  `claude-haiku-5-5` by default, structured JSON output, low effort). Both use the standard
  library's `urllib` (`ai/adapters/_http.py`, with retries on 429 and 5xx), so there is no new
  dependency and no provider SDK. Only `ai/adapters/` contains networking code; a test enforces it.
- **Config (`ai/config.py`):** command-line options, then environment variables (`CSFV_AI_PROVIDER`,
  `CSFV_AI_MODEL`, `CSFV_AI_ENDPOINT`, `CSFV_AI_OPTIONS`). The API key comes only from the
  environment (`CSFV_AI_API_KEY`, `ANTHROPIC_API_KEY`, `OPENAI_API_KEY`) and is never written to a
  report, the cache or the terminal. The CLI prints which host receives claims before it starts.
- **Passages (`passages.py`):** a citation resolves to a document through the source registers (by
  path, then title words), or by name for UC1's document citations; the locator then selects a
  section (to the next heading of the same level) or a numbered paragraph (with its
  subparagraphs). Citations without a locator are looked up by ID (an interview heading, a CSV
  row). Whole-document citations are not sent. Passages are cut at 2,500 characters.
- **Check type `citation_support`:** in the `ai-advisory.uc1/2/3` profiles, added to the run only
  with `--ai`. *Does not support* is a warning, *supports only part* is info. Findings quote the
  passage and the model's reason. They never affect the exit status.
- **Prompt:** `ai/prompts/support-v1.txt`, versioned; the model sees only the claim, the citation
  and the cited passage, marked as data to resist instructions inside them. Answers are parsed
  strictly (`<think>` blocks dropped, JSON extracted); anything else is *unclear*.
- **Cache:** SQLite (`.csf-verify-cache/ai.sqlite`) keyed by a hash of (prompt version, model,
  claim, passage), so reruns are repeatable and free. `--ai-limit` caps new questions.
- **Evaluation:** `csf-verify ai eval` runs 33 labeled cases on the example's sources
  (`examples/device-lifecycle/ai-eval/cases.yaml`) and prints agreement, catches and false alarms.
- **Not in the browser page** in v0.6: Pyodide cannot reach a local Ollama without extra browser
  permissions, and a hosted key in a web page needs more care than v0.6 gives it.

## Reports and outputs

| Output | Audience | Notes |
| --- | --- | --- |
| `report.html` | Reviewer | Single self-contained, interactive file that works offline. See [HTML report](#html-report) |
| `report.md` | Reviewer, tickets | Same content as HTML, pasteable into issues or wikis |
| `analysis.annotated.xlsx` | Reviewer | Copy of the input with a "csf-verify findings" column and cell fill by severity; the original file is never modified |
| `findings.json` | Tools | Validated against `schemas/findings.schema.json`; includes run metadata (tool version, profile versions, Core snapshot hash, input hashes) |
| `findings.sarif` | CI | SARIF 2.1.0 so findings show in GitHub code scanning and similar tools |

Report wording stays neutral: a finding says what rule a row breaks and why, never that the
organization is compliant or not.

## HTML report

The product spec's acceptance criteria define what the report must do: R1 to R13 in v0.1, R14 and
R15 added in v0.2. This section says
how.

**One renderer, a pure function.** `report/html.py` turns a `FindingsReport` (the same object
serialized to `findings.json`) plus the loaded rows and Core text into one HTML string. It does no
file or network I/O; the CLI writes the string to disk. `csf-verify report findings.json` re-renders
from saved findings, and the browser build calls the same function under Pyodide, so the CLI and
the browser show the same report.

**Everything inline.** The template (Jinja2, autoescape on) inlines `report.css` and `report.js`
from the package and embeds the data. No CDN, web font, image file or framework; system fonts
only. A Content Security Policy in a `<meta>` tag allows only what the file itself contains:

```html
<meta http-equiv="Content-Security-Policy"
      content="default-src 'none'; style-src 'unsafe-inline'; img-src data:; script-src 'sha256-…'">
```

The script hash is computed at render time from the inlined script, so the policy stays exact and
the output stays deterministic. Links in the file (for example to the online rule reference) only
open when clicked; nothing loads when the page opens.

**Server-side charts, client-side interaction.** Charts are inline SVG drawn in Python by
`charts.py`, so they are deterministic, print well and show without JavaScript. The script only adds
behavior on top of HTML that is already complete (progressive enhancement):

| Element | Rendered in Python | Added by the script |
| --- | --- | --- |
| Summary tiles | Counts by severity and layer, run metadata, input hashes | Nothing |
| Findings by Function (quick summary, first) | Stacked horizontal bars per Function: rows with no findings, with warnings only, with errors | Click a bar to filter the table |
| Outcome map (main chart) | Grid of every outcome row grouped by Category, each cell shaded by its most severe finding, with the outcome ID as text and a tooltip via `<title>` | Click a cell to filter the table to that row |
| Top rules | Bar chart of finding counts per rule | Click a bar to filter by rule |
| Findings table | A plain `<table>`, sorted by Function, outcome order, severity, rule | Filters, search, column sort, visible count, keyboard navigation |
| Finding detail | A `<details>` element per finding, `id="finding-<id>"` | Opens and scrolls to the finding named in the URL fragment |

The script is plain JavaScript in one file (target under 30 KB), with no dependencies and no build
step, so contributors need no Node toolchain. It reads the rows already in the table rather than a
second copy of the data, which keeps the file small and the two views from drifting.

**Stable finding IDs.** `id` is the first 12 hex characters of the SHA256 of `rule_id`, sheet, cell
and outcome ID. It is added to the `Finding` model and to `findings.json`, so links, SARIF results
and the annotated workbook all name a finding the same way.

**Determinism.** No timestamps, random values or unordered output in the page. The run timestamp
comes only from run metadata and is omitted when `SOURCE_DATE_EPOCH` is set, which the golden tests
set.

**Safety.** Everything from the analysis, sources and records is untrusted text. Jinja2 autoescape
handles HTML; the script writes text with `textContent`, never `innerHTML`; SVG labels are escaped
in `charts.py`. A fixture with markup and script in every cell (R12) guards this.

**Presentation.** A color-blind-safe palette with one color per severity, always paired with a
text label and symbol (✕ error, ! warning, i info); WCAG 2.1 AA contrast; a light theme in v0.1 and a dark theme via `prefers-color-scheme` in v0.2
(R15); a print stylesheet that hides controls, opens every detail and keeps charts.
The header names the tool, profile and Core versions and input hashes; the footer repeats the SP
1353 qualified-review sentence and states that the report lists rule findings and is not a
compliance determination.

**Size and speed.** The example pack's report stays under 500 KB. The table renders as static
HTML and filtering hides rows by toggling an attribute, so large reports stay fast; v0.2 proves it
with a 5,000-finding fixture that must open in under 2 seconds (R14).

### Open-source components for the report

We compared proven open-source chart and table libraries against the acceptance criteria before
deciding to write the three charts and the table script ourselves. Versions, licenses and sizes
were checked on npm and PyPI on December 3, 2026; "inlined" is the minified file that would be
copied into every report.

| Candidate | License | Latest | Inlined size | JS off (R4) | Byte-identical (R8) | Works in the browser build | Verdict |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Vega-Lite + Vega + vega-embed | BSD-3-Clause | 6.5.0 / 6.4.0 / 7.4.0 | about 840 KB | No, draws in the browser | Spec is; drawing is not in the file | Yes | No: too large, blank without JS |
| Altair + vl-convert (static SVG from Python) | BSD-3-Clause | 6.3.0 / 1.9.0 | 0 (SVG only) | Yes | Not guaranteed across vl-convert versions | No: vl-convert is a native Rust/Deno wheel with no Pyodide build | No: breaks the browser build |
| Apache ECharts | Apache-2.0 | 6.1.0 | about 1.1 MB (full build) | No (server rendering needs Node) | No | Yes | No: size, blank without JS |
| Plotly.js | MIT | 4.3.1 | about 4.8 MB | No | No | Yes | No: size alone fails the 500 KB budget |
| Chart.js | MIT | 4.6.2 | about 210 KB | No (canvas) | No | Yes | No: canvas is not readable by screen readers or without JS |
| uPlot | MIT | 1.6.32 (Mar 2025) | about 51 KB | No (canvas) | No | Yes | No: built for time series, canvas |
| matplotlib (SVG from Python) | Matplotlib license (BSD-style) | 3.11.2 | 0 (SVG only) | Yes | Yes, with `svg.hashsalt` set and no date metadata | Yes, but adds numpy and several MB to the page load | Fallback if we ever need many chart types |
| DataTables | MIT | 3.1.6 | about 124 KB plus CSS | Enhances an existing table | Yes | Yes | Not needed for our filters |
| Tabulator | MIT | 6.7.1 | about 455 KB | No, builds the table in JS | Yes | Yes | No: size |
| Grid.js | MIT | 6.2.0 (Mar 2024) | about 53 KB | Replaces the HTML table | Yes | Yes | No: replaces the static table, slow release pace |
| List.js | MIT | 2.3.1 (Jan 2021) | about 19 KB | Enhances an existing table | Yes | Yes | No: unmaintained since 2021 |
| simple-datatables | LGPL-3.0 | 10.4.0 | about 105 KB (unminified) | Enhances an existing table | Yes | Yes | No: copyleft code inlined in every report |

**Decision.** No third-party JavaScript, CSS or font goes into `report.html`. Our charts are three
simple shapes (stacked bars, a grid of cells, plain bars), and drawing them as SVG in Python is
about 200 lines that satisfy every criterion, while every browser library fails R4 (blank with
JavaScript off) and most fail the size budget. The table script needs only filter, sort and search
on a table that already exists, which is about 300 lines of plain JavaScript. If the report later
needs many more chart types, matplotlib's SVG output is the fallback, because it already runs under
Pyodide; Altair and vl-convert are not, because vl-convert does not.

Proven open source still does the hard parts, outside the report file:

| Component | Use | License | Pin | Where |
| --- | --- | --- | --- | --- |
| Jinja2 | Report template, autoescape | BSD-3-Clause | `jinja2>=3.1.6,<4` | Runtime (already a dependency) |
| MarkupSafe | HTML escaping used by Jinja2 and `charts.py` | BSD-3-Clause | `markupsafe>=3.0.4,<4` | Runtime |
| Okabe-Ito palette | Color-blind-safe severity colors, checked for WCAG AA contrast | Published color values, no license needed; cite Okabe and Ito (2008) | n/a | Values in `report.css` |
| Playwright for Python, pytest-playwright | Browser tests with network blocked, JS on and off, print snapshot | Apache-2.0 | `playwright==1.65.3`, `pytest-playwright==0.10.0` | Dev only |
| axe-core via axe-playwright-python | Accessibility scan (R10) | axe-core MPL-2.0; check the wrapper's license file before adding it | `axe-core 4.14.1` via `axe-playwright-python==0.1.10` | Dev only, never shipped |

Exact versions are locked in `uv.lock`; runtime ranges stay open enough for Pyodide's builds.

**Notices.** Because `report.html` contains only csf-verify's own code, a report needs no third-party
notice. Jinja2 and MarkupSafe are installed as normal dependencies, not copied into the repository,
so their licenses travel with their own packages; `THIRD_PARTY.md` lists them, the dev-only tools
and the Okabe-Ito citation. Dev-only tools are never distributed. If third-party code is ever
inlined into the report, it must be under a permissive license (MIT, BSD or Apache-2.0, not LGPL,
GPL or MPL), pinned by version and SHA256, and its license text must be embedded in the report.

**Tests.** Golden test on the example pack's `report.html` with `SOURCE_DATE_EPOCH` set; a static
test for R2 that parses the file and rejects any external reference; Playwright browser tests (dev
dependency only, never at runtime) that block all network and assert zero requests (R3), run with
JavaScript on and off (R4), exercise filters, sorting, search and fragment links (R5 to R7), take a
print-media snapshot (R11), and run an axe-core accessibility scan (R10). v0.2 adds the
5,000-finding timing test (R14) and the scan in the dark theme (R15).

## Browser page

Added in v0.5 so that people who don't use a command line can run the checks. It runs the same
package, not a rewrite, so the CLI's tests and golden files cover it too.

- **Runtime.** Pyodide 314.0.8 (CPython 3.14 compiled to WebAssembly) runs in a module Web Worker,
  so the page stays responsive. The worker loads Pyodide's own builds of pydantic, pydantic-core,
  PyYAML, Jinja2, MarkupSafe and lxml (`web.PYODIDE_PACKAGES`), then unpacks
  `csf-verify-bundle.zip`: csf-verify with its profiles and examples, plus the pure-Python
  openpyxl, et_xmlfile, python-docx and pypdf, zipped from the local installation. No micropip and
  no PyPI at run time.
- **Flow.** `app.js` reads the chosen files as bytes and transfers them to the worker, which
  writes them into Pyodide's in-memory file system and calls `csf_verify.browser.check(request)`.
  That builds `RunInputs`, calls `engine.run`, and renders every output with
  `outputs.render_outputs`, the same function `csf-verify check` writes files with. Outputs come
  back as bytes; the page offers each as a Blob download and shows `report.html` in a sandboxed
  frame (`sandbox="allow-scripts"`, no same-origin access) that fills the page's Report tab
  (since 1.2.1; the form has the other tab). For printing, a link opens the report's Blob in a
  browser tab of its own: the same file a user who downloads the report opens, under the same
  policy (autoescaped text, no script but the report's own, allowed by its hash).
- **Caching.** `build_site` names each file the page loads with its content hash
  (`app.css?v=...`, `app.js?v=...`, `worker.js?v=...`, and the bundle through `config.json`, which
  the worker always revalidates). GitHub Pages lets browsers keep files for 10 minutes; without
  the hashes, a browser that had the previous release cached ran its old styles, script and
  checker under the new page (1.2.0).
- **Same results.** Unit tests run `browser.check` in CPython and the end-to-end test runs it in
  Chromium under Pyodide; both reproduce the examples' `expected/` files byte for byte.
- **Privacy and policy.** The page's Content Security Policy allows only its own origin
  (`connect-src 'self'`), plus the report's script by hash because the report frame and the report tab, made
  from a Blob, inherit the page's policy. The worker's policy (sent by `csf-verify ui` as a header) allows scripts and
  fetches only from the page and Pyodide's location, and `'wasm-unsafe-eval'`. The end-to-end test
  checks that every request goes to those two hosts and is a GET.
- **Serving.** `csf-verify ui` builds the site into a temporary folder (`web.build_site`) and
  serves it with the standard library on 127.0.0.1, port 8765 or the next free one, and opens the
  browser. `--pyodide-dir` serves a local Pyodide (see `scripts/fetch_pyodide.py`) so nothing comes
  from the internet; `--out` writes the static site for hosting. `csf-verify-ui.sh` and `.cmd`
  at the repository root find uv or Python 3.11+, install into `.venv-ui` if needed, and otherwise
  print links to python.org and uv.
- **Hosting.** GitHub Pages hosting waits for the public repository (v1.0). The same `--out`
  folder is what Pages will serve.

## Stack, testing, CI

- **Language and packaging:** Python 3.11+, `uv` for environments and builds, published to PyPI.
  Runtime deps: pydantic v2, typer, openpyxl, pyyaml, jinja2, markupsafe, python-docx, pypdf. The
  AI layer (v0.6) adds none: it uses the standard library's `urllib` and `sqlite3`. RapidFuzz was replaced in v0.5 by `fuzzy.py`, which gives the
  same scores in pure Python (a test compares them), because Pyodide has no RapidFuzz build. Dev deps add pytest, ruff, mypy, Playwright and axe-playwright-python for the report
  tests (see [Open-source components for the report](#open-source-components-for-the-report)).
  All must stay usable under Pyodide for the browser build.
- **Quality:** ruff (lint and format), mypy in strict mode on `src/`, pytest with coverage of at
  least 90% on `checks/` and `profiles/`.
- **Tests:** each check type has passing and failing fixtures; each profile rule has at least one
  fixture that triggers it; golden tests compare the example pack's `findings.json` with
  `expected/`; a schema test validates every profile and report.
- **CI:** GitHub Actions on Linux, macOS and Windows for Python 3.11 to 3.13; the AI layer is tested
  with a fake `Judge` and a stand-in HTTP server on 127.0.0.1, never a live model.
- **Releases:** semantic versions, CHANGELOG, signed tags; profiles carry their own versions,
  recorded in every report.

## Milestones

| Release | Contents | Exit criterion |
| --- | --- | --- |
| v0.1 | Core loader, UC2 baseline profile, universal checks, interactive HTML report, JSON and Markdown reports, example pack with expected reports | `csf-verify demo` reproduces the expected reports, and the HTML report meets acceptance criteria R1 to R13 |
| v0.2 (released 2026-12-11) | UC3 profile, annotated XLSX, SARIF, abbreviated-prompt profile. The planned public-comment extension profile was dropped: NIST has not ruled on those comments | HTML report still meets R1 to R13 with UC3 rows and adds R14 (5,000-finding speed) and R15 (dark theme) |
| v0.3 (released 2026-12-11) | User guide, privacy, security and contributing pages, validation showcase (each rule with its source quote, passing and failing examples and the covering test), a clean example with zero findings | Every page builds into the docs site; tests back each privacy promise; the validation page is generated and checked in CI |
| v0.4 (released 2026-12-11) | UC1 narrative input (Markdown, DOCX) and UC1 profile, with a synthetic example | Planted-mistake example caught rule for rule, as in UC2 and UC3 |
| v0.5 (released 2026-12-11) | Web interface: the same package via Pyodide (Python compiled to WebAssembly) in a static page; files read in the browser, nothing uploaded; the page shows the same `report.html` in a sandboxed frame and offers it as a download. `csf-verify ui` serves the page on localhost; a launcher checks for uv/Python and links to the download page if missing. GitHub Pages hosting waits for the public repo (v1.0) | `csf-verify demo` output, including a byte-identical `report.html`, reproduced in the browser |
| v0.6 (released 2026-12-11) | AI-assisted layer with eval | Agreement documented for two local models (`qwen3.5:4b` and `gemma4:e4b` via Ollama, 91% each on 33 cases, no false alarms). The hosted-model measurement waits until the user provides an API key |
| v1.0 (released 2026-12-11) | Core from the CSF 2.0 Reference Tool export, CSF 1.1 identifier messages, community profiles review; public repository, docs site on GitHub Pages, hosted browser page, PyPI package | Ready for submission to NIST's community resources page |
| v1.1 (released 2026-12-18) | Hardening on real AI output (three Claude models; local qwen, gemma and Qwen4 runs): fewer false alarms, cited policy sections must exist, citation keys from the answer's own register, empty answer sheets reported as missing, split-by-Function prompt runs labelled as a variant (not NIST's method) in every output, result line and summary tiles in the report | The three Claude workbooks run as fixtures with 16 planted mistake kinds each caught; hand check of every finding published |
| v1.2 (released 2026-12-19) | Community profile coverage check: a Use Case 3 Target Profile covers every outcome a community profile selects, read from NIST's draft Community Profile template or a CSV with its headers (labelled extension). Also a CSF identifiers only mode for any file (`--use-case ids`), a friendlier browser page, three more checks from the full prompts and known limitations F3 and F5 fixed | The UC3 example's fictional community profile and its planted mistake caught; tested against the pinned template; documented in `guide/community-profiles.md` |
| v1.3 (released 2026-12-19) | NIST Privacy Framework 1.0 catalog beside the CSF Core, for the Genomic Data profile: snapshot built from NIST's CPRT export (`reference/nist-privacy-framework-1.0/`), always-on `privacy-framework-1.0` profile, Privacy Framework outcomes counted in community coverage; known limitation F14 fixed for them | Privacy Framework IDs and text checked like CSF outcomes; the UC3 example's Privacy Framework rows and their planted mistakes caught |
| v1.4 | Reviewer experience in `report.html` and the browser page: summary at the top, findings grouped by CSF Function with severity filters; a print stylesheet so the report saves as a clean PDF for audit files, with the run date and csf-verify version on every page (the date is opt-in, so default output stays byte-identical); charts of findings by Function and of CSF Core coverage (outcomes addressed out of 106); a list of the prompt requirements with no check, from a map of every sentence in the pinned NIST prompts. Still one self-contained, offline file | R1 to R15 still hold; the printed report keeps every finding, its rule and its cell; usability checked with reviewers on the synthetic examples; accessibility tests pass; a test fails on any prompt sentence missing from the map |
| v1.5 | Informative references check: every control an analysis cites for an outcome (for example "SP 800-53 AC-2" for PR.AA-01) exists and maps to that outcome in NIST's published OLIR mappings (SP 800-53 Rev. 5 first). Deterministic against the pinned mapping files; an optional AI judgement on top (does the cited control's text support the claim?) stays advisory, like the other AI checks | Planted made-up and mismatched references in a synthetic example are all caught with no false findings on the clean example; any AI layer has a measured agreement rate on a labelled case set before release |
| v1.6 | Checkable quotes: an opt-in prompt variant (not NIST's method) in which the AI quotes the sentence behind each citation, and a deterministic check that the quote is in the cited document. Built only if a test on real models, small local ones included, supports it | The test's results are published; planted invented and altered quotes are all caught with no false findings on the clean example |

## Open technical questions

- [x] Confirm table layouts, citation formats and status sets from NIST's full prompts (done Dec 2).
- [x] Halverston example approved Dec 2: ships unmodified under `examples/nist-sp1353-halverston/`
  with NIST's README, checksums and a NOTICE crediting it as NIST's official SP 1353 IPD example.
- [x] Delivery decided Dec 2: Python CLI and library first, browser build after v1.0.
- [x] Dec 11: browser build moved to v0.5, before v1.0 (web access for non-developers). Pyodide
  rather than a JavaScript rewrite, so the browser runs the same tested checks. The repo was
  private until v1.0; since then the page is also on GitHub Pages.
- [x] axe-playwright-python 0.1.10 license checked Dec 3: MIT; it bundles axe-core 4.14.1
  (MPL-2.0). Dev-only.
- [x] v0.1 build choices (Dec 3): no timestamp in any output unless `SOURCE_DATE_EPOCH` is set;
  finding details are always-visible `<article>` elements rather than `<details>`, because print
  styles cannot open closed `<details>`; a finding ID may add a discriminator (for example the
  cited ID) when one rule fires twice on one cell.
- [x] Reporting decided Dec 3: interactive, self-contained HTML report in v0.1; templates and
  inline SVG, no AI-generated UI. No third-party JS or CSS in the report after comparing Vega-Lite,
  Altair, ECharts, Plotly, Chart.js, uPlot, matplotlib and five table libraries.
- [ ] Browser build: host Pyodide's files on the same GitHub Pages site rather than a CDN, so the
  page also makes no third-party requests. Measured in v0.5: the page needs about 17 MB of
  Pyodide (core plus nine packages, `scripts/fetch_pyodide.py`), and with a warm cache it is ready
  in about 4 seconds. Decide at v1.0.
- [x] Confirm the CPRT JSON export URL (done 2026-12-11; `reference/nist-csf-2.0/README.md`).
- [x] Decide how UC1's .docx output is parsed into sections and per-category statuses: by
  headings, with one subsection per Category ID and a `Status:` line (v0.4, `loaders/document.py`).
