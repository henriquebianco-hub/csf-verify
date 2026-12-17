# Rules - what csf-verify is and the rules no change may break

Read before any change to the code, profiles, reports or docs. Moved here from `CLAUDE.md`.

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
