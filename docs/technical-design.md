# csf-verify: technical design

*Draft, December 2, 2026. Implements [product-spec.md](product-spec.md) as decided: Python library
and CLI first (browser build after v1.0), UC2 first, NIST's full prompts as the baseline, rules in
versioned YAML profiles, deterministic checks with an optional AI layer.*

## Pipeline

A run is a straight, pure pipeline: same inputs and profile versions give byte-identical
deterministic output.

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
  --records inventory.csv --out report/ [--profile sp1353-comments-2026] \
  [--prompt-variant abbreviated] [--ai]
csf-verify demo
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
    report/             # json.py, sarif.py, html.py (Jinja2), markdown.py, xlsx_annotate.py
  profiles/
    csf-2.0/profile.yaml
    sp1353-ipd/{uc1,uc2,uc3}.yaml              # full prompts (default)
    sp1353-ipd-abbreviated/{uc1,uc2,uc3}.yaml  # slide prompts
    sp1353-comments-2026/profile.yaml          # extension, off by default
  reference/nist-sp1353-ipd/   # pinned NIST prompts and template, with SHA256
  schemas/              # JSON Schemas: profile, findings report
  examples/
    device-lifecycle/   # synthetic org, sources, register, inventory, analysis-uc2.xlsx, expected/
    nist-sp1353-halverston/   # NIST's official example files, unmodified, with NOTICE
  tests/                # unit per check type, golden tests on examples, profile schema tests
  docs/                 # MkDocs: quick start, reviewer guide, rule reference (generated), profile authoring
  CLAUDE.md  README.md  LICENSE  NOTICE  CONTRIBUTING.md  CHANGELOG.md  pyproject.toml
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
| `risk_entry_as_evidence` | an open risk register entry cited as evidence of a practice or a Strength | UC2 baseline; UC1, UC3 via extension |
| `priority_floor` | an outcome driven by a Mandatory requirement is not targeted below Mandatory | UC3 |
| `label_required` | Partially addressed / Not addressed rows that propose a target carry "Best practice applied:" and a named standard | UC3 |
| `section_present`, `cross_reference` | required sections exist (UC1 1–6, UC2 parts 1–4, UC3 notes a–e); every Undetermined or "not observed" row appears in the Assumptions table; best-practice rows appear in note (a) | All |
| `forbidden_terms` | maturity scores, tiers, benchmarks, remediation advice where the prompt forbids them (heuristic, warnings) | UC1, UC2 |
| `record_consistency` | declared comparisons against the system of record, e.g. a patch claim vs inventory patch levels and support end dates | All |

New rules that fit an existing check type need only YAML. A new check type is a small Python
function plus tests.

## Loaders

- **CSF 2.0 Core:** a JSON snapshot exported from NIST's
  [CPRT](https://csrc.nist.gov/projects/cprt/data-formats), stored in the package with its SHA256 and
  export date, and parsed against the published
  [CPRT schema](https://csrc.nist.gov/csrc/media/Projects/cprt/documents/schema/cprt_schema.json)
  (documents, elements, relationships, relationship types). `csf-verify core update --from <file>`
  swaps in a new export after a schema check. Offline by default; the exact CPRT export URL still has
  to be confirmed from the catalog UI.
- **Analysis tables:** openpyxl for XLSX, the stdlib csv module for CSV. Sheet, header row and column
  letters come from the profile layout and can be overridden on the command line for non-template
  layouts. Merged cells and line breaks inside cells are handled explicitly, since AI tools produce
  both.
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
Profile", header row 1, columns A–S, 134 outcome rows of which 106 are Subcategories), so users of
the template need no column mapping.

Every loader accepts bytes as well as a path, so the browser build can reuse it.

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

- **Adapters in v1:** `openai_compat` (any OpenAI-compatible endpoint, including local Ollama, vLLM
  or LM Studio) and `anthropic`. Both use plain HTTPS via httpx, so no provider SDK is a hard
  dependency.
- **Config:** `csf-verify.toml` or environment variables (`CSFV_AI_ENDPOINT`, `CSFV_AI_MODEL`, API
  key from the provider's usual variable). No key is ever written to reports or the cache.
- **Prompt:** versioned text file in the package; the model sees only the claim and the cited
  passage, never the whole corpus.
- **Cache:** SQLite keyed by hash of (prompt version, model, claim, passage), so reruns are
  repeatable and cheap.
- **Evaluation:** `csf-verify ai eval` runs the labeled cases in the example pack and prints
  agreement per model.

## Reports and outputs

| Output | Audience | Notes |
| --- | --- | --- |
| `report.html` | Reviewer | Single self-contained file. Top: verdict, counts by severity and layer, profile versions, the SP 1353 qualified-review sentence. Then findings grouped by outcome, each with rule, quote of its source, and a link to the rule reference |
| `report.md` | Reviewer, tickets | Same content as HTML, pasteable into issues or wikis |
| `analysis.annotated.xlsx` | Reviewer | Copy of the input with a "csf-verify findings" column and cell fill by severity; the original file is never modified |
| `findings.json` | Tools | Validated against `schemas/findings.schema.json`; includes run metadata (tool version, profile versions, Core snapshot hash, input hashes) |
| `findings.sarif` | CI | SARIF 2.1.0 so findings show in GitHub code scanning and similar tools |

Report wording stays neutral: a finding says what rule a row breaks and why, never that the
organization is compliant or not.

## Stack, testing, CI

- **Language and packaging:** Python 3.11+, `uv` for environments and builds, published to PyPI.
  Runtime deps: pydantic v2, typer, openpyxl, pyyaml, jinja2, python-docx, pypdf, httpx, rapidfuzz.
  All must stay usable under Pyodide for the browser build.
- **Quality:** ruff (lint and format), mypy in strict mode on `src/`, pytest with coverage of at
  least 90% on `checks/` and `profiles/`.
- **Tests:** each check type has passing and failing fixtures; each profile rule has at least one
  fixture that triggers it; golden tests compare the example pack's `findings.json` with
  `expected/`; a schema test validates every profile and report.
- **CI:** GitHub Actions on Linux, macOS and Windows for Python 3.11 to 3.13; the AI layer is tested
  with a fake `Judge`, never a live model.
- **Releases:** semantic versions, CHANGELOG, signed tags; profiles carry their own versions,
  recorded in every report.

## Milestones

| Release | Contents | Exit criterion |
| --- | --- | --- |
| v0.1 | Core loader, UC2 baseline profile, universal checks, JSON and Markdown reports, example pack with expected report | `csf-verify demo` reproduces the expected report |
| v0.2 | UC3 profile, HTML report, annotated XLSX, SARIF, extension profile, abbreviated-prompt profile | Extension catches the planted mistakes the baseline cannot |
| v0.3 | UC1 narrative input (Markdown, DOCX), AI-assisted layer with eval | Documented agreement rate on labeled cases for at least one local and one hosted model |
| v1.0 | Docs site, rule reference, contributor guide, PyPI release | Ready for submission to NIST's community resources page |
| v1.x | Browser build: same package via Pyodide in a static page on GitHub Pages; files read in the browser, nothing uploaded | `csf-verify demo` output reproduced in the browser |

## Open technical questions

- [x] Confirm table layouts, citation formats and status sets from NIST's full prompts (done Dec 2).
- [x] Halverston example approved Dec 2: ships unmodified under `examples/nist-sp1353-halverston/`
  with NIST's README, checksums and a NOTICE crediting it as NIST's official SP 1353 IPD example.
- [x] Delivery decided Dec 2: Python CLI and library first, browser build after v1.0.
- [ ] Confirm the CPRT JSON export URL and whether a CSF 2.0 OSCAL catalog exists to load instead.
  The NIST template's columns A and B are a fallback source for IDs and outcome text.
- [ ] Decide how UC1's .docx output is parsed into sections and per-category statuses (v0.3).
