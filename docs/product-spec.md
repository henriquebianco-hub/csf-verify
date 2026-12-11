# csf-verify: product spec

*Draft, December 2, 2026. Updated December 3, 2026: the interactive HTML report is a v0.1
requirement.*

## Problem and product

csf-verify is an open-source tool that checks an AI-generated NIST CSF 2.0 analysis against the
rules of the use case it claims to follow, the official CSF 2.0 Core, and the organization's own
records. NIST's draft [SP 1353](https://csrc.nist.gov/pubs/sp/1353/ipd) (Aug 19, 2026) shows
organizations how to have AI draft CSF analyses and says that "AI-generated content should always be
reviewed by qualified personnel." No open tool helps that reviewer today. csf-verify gives them a
report of every finding, its severity, the rule it breaks, and where that rule comes from.

## Users and success

The primary user is the reviewer the draft calls "qualified personnel": a compliance analyst, GRC
lead or consultant who received a CSF table from an AI tool and must sign off on it. They work in
Excel, not a terminal, at under-resourced critical infrastructure operators and the firms that serve
them. A secondary user is a developer or tool vendor who wants to run the checks in a pipeline.

| Measure | Target for first 12 months |
| --- | --- |
| Time from install to first report on the example pack | Under 10 minutes |
| External GitHub issues or pull requests | 20 or more, from 5+ people |
| Listing on NIST's [Community-Submitted CSF 2.0 Resources](https://www.nist.gov/cyberframework/csf-20-resources-0) page | Submitted once v1.0 ships |
| Pilots with real organizations | 2 or more |
| Baseline update after SP 1353 is finalized | Profile change only, no engine code change |

## MVP scope

v0.1 covers Use Case 2 (Current State Profile) plus the checks that apply to every use case, and
ships the interactive HTML report described under [Reviewer report](#reviewer-report); v0.2
adds Use Case 3 (Target State Profile); v0.4 adds Use Case 1 (Governance Review). UC2 goes first
because it is a table on NIST's Organizational Profile template, has the most checkable rules, and is
the base UC3 builds on. UC1 is free-form narrative, so it needs document parsing and more judgment.

**Rule source.** The baseline follows NIST's full prompts ("Use Case N - Full Prompt.txt" in the
SP 1353 IPD supplemental ZIPs, copied with checksums in `reference/nist-sp1353-ipd/`). The PDF says
its slide prompts are "abbreviated for illustrative purposes" and that the supplemental files hold "a
more comprehensive prompt". A second, smaller profile covers analyses made with the abbreviated slide
prompts. The two disagree in three places, noted below. The complete list, about 45 checkable rules,
lives in the profiles.

| Check | Use case | Source (SP 1353 IPD) |
| --- | --- | --- |
| CSF ID exists; outcome text matches the official Core | All | CSF 2.0 Core (CPRT data) |
| Status from a closed set: Aligned / Partial / Misaligned / Not addressed, judged on internal consistency across the artifacts, not alignment to CSF | UC1 | Full prompt, Objective and status definitions |
| Exactly six GOVERN categories (GV.OC, RM, RR, PO, OV, SC), in order, no others | UC1 | Full prompt, Context |
| Every evidentiary claim cites document and locator (control ID, risk ID or named section) | UC1 | Full prompt, Style |
| Six required sections, including a status matrix with legend; no remediation, priorities, maturity scores or benchmarks | UC1 | Full prompt, Style and Response |
| Part 1 is a source register with short IDs (POL-xx, RR-xx, INT-xx); every citation resolves to it | UC2 | Full prompt, Response parts 1 and 4 |
| All 106 Subcategories, in template order, none added, dropped, merged or duplicated | UC2 | Full prompt, Response part 2 |
| Column H prefix is Strength / Partial / Gap / Undetermined; Undetermined means sources silent or too thin | UC2 | Full prompt, part 2. Abbreviated prompt has only three prefixes |
| No blank G or H cell; "Use Undetermined rather than guessing" | UC2 | Full prompt, part 2 |
| "An uncited assertion is a fabrication"; every claim carries a citation ID | UC2 | Full prompt, Evidence rules and Style |
| Risk register evidences practice (H) only where it describes implemented treatment; "An open risk item corroborates a gap, not a control" | UC2 | Full prompt, Evidence rules |
| G and H at most 40 words; "(documented process; not observed)" rows and every Undetermined row appear in the Assumptions table | UC2 | Full prompt, parts 2 and 3 |
| Out-of-scope outcomes marked "Not applicable — reason", not Gap | UC2 | Full prompt, Context |
| All 134 rows; columns C, D, L, M, N, O, P, Q populated; other columns untouched | UC3 | Full prompt, Objective 1 and Response |
| Column N states Addressed / Partially addressed / Not addressed; any extension prefixed "Best practice applied:" with the standard named | UC3 | Full prompt, Objective 3 |
| All citations in column Q, not inline in N; requirements, then Handbook, then register | UC3 | Full prompt, Objective 1 and Style. Abbreviated prompt says inline in N |
| N is an imperative sentence of at most 55 words; O at most 40 words; P role titles only | UC3 | Full prompt, Style |
| Target Priority (L) is Mandatory / High / Medium / Low; a Mandatory requirement is never targeted below Mandatory; Tier (M) only on Function and Category rows | UC3 | Full prompt, Objectives 1 and 2 |
| Assumptions & Evidence Gaps sheet with sections (a) to (e) | UC3 | Full prompt, Response 2. Abbreviated prompt has (a) to (c) |
| Claims agree with the system of record (inventory, control status) | All | PDF pp. 3, 7: users validate "inputs, assumptions, and outputs"; method is ours |

The UC2 full prompt ends by asking the AI to verify its own work: 106 rows, every G and H filled,
every citation resolves, no duplicate IDs. csf-verify runs those same checks independently. Two
general statements from the draft also anchor the report: the qualified-review sentence (pp. 3, 7)
and that AI-assisted mappings should "retain identifiers, source context, provenance, and statuses"
(p. 7).

## Interface, inputs, outputs

A Python library with a CLI on top (`pip install`, one command), reading the spreadsheets
practitioners already have and writing results back into a spreadsheet they can open. From v0.5, a
browser version runs the same engine locally in the page (no install, no upload to any server),
opened with `csf-verify ui` and, from v1.0, hosted free on GitHub Pages.

| Area | v1 | Later |
| --- | --- | --- |
| AI analysis | XLSX or CSV on NIST's Organizational Profile template (UC2, UC3); column mapping configurable for other layouts; DOCX or Markdown report for UC1 (v0.4) | |
| Organization sources | Markdown, TXT, CSV, XLSX, DOCX, PDF text; a source register (CSV) listing each document and its ID | OSCAL inputs |
| System of record | CSV or XLSX (inventory, control status) with a small declared schema | Connectors to CMDB or GRC tools |
| CSF 2.0 Core | Vendored snapshot of NIST's [CPRT](https://csrc.nist.gov/projects/cprt/data-formats) JSON export, with version and checksum; a command to refresh it | |
| Report for reviewers | Interactive, self-contained HTML (see [Reviewer report](#reviewer-report)) and Markdown: summary first, then findings by row with severity, rule, and source | |
| Annotated workbook | The original XLSX with findings added as a column and cell highlights | |
| Machine-readable | JSON with a published schema; SARIF so findings show in CI tools | OSCAL Assessment Results |

The CLI exits non-zero when errors are found, so it can gate a pipeline.

## Reviewer report

The HTML report is how most reviewers will meet csf-verify, so it is a core requirement from v0.1,
not a later add-on. It is one HTML file written next to the Markdown, JSON and SARIF output from
the same findings. The reviewer opens it by double-clicking, with no install, server or internet
connection, and can attach it to an audit file as evidence of the review.

What the reviewer sees, top to bottom:

1. **Run summary.** Rows checked, findings by severity, findings by layer (baseline, extension,
   AI-assisted advisory, each counted separately), the input files with their SHA256, the profile
   and Core versions used, and the SP 1353 sentence that AI-generated content "should always be
   reviewed by qualified personnel."
2. **Charts.** First a quick summary: rows with and without findings for each CSF Function (GV,
   ID, PR, DE, RS, RC). Below it the main chart, a map of every outcome in the analysis, one cell
   per row, shaded by its most severe finding. Then the rules that fired most often. These are a
   starting set: a chart that confuses reviewers more than it helps can be replaced in a later
   release, as long as the acceptance criteria still hold.
3. **Findings table.** Every finding with outcome ID, cell, severity, layer, rule and message.
   The reviewer can filter by Function, Category, severity, layer and rule, search the text, and
   sort any column. Clicking a chart bar or map cell filters the table to those rows.
4. **Finding detail.** Opening a finding shows the cell it refers to (sheet, column and row), the
   cell's full text, the outcome ID and official outcome text, the rule ID, its source document,
   locator and quote, and, for extension findings, the label "Extension, not NIST guidance".

### Acceptance criteria

v0.1 ships the report complete for its scope (Use Case 2). It is done when all of these hold on
the example pack:

| # | Criterion | How it is checked |
| --- | --- | --- |
| R1 | `csf-verify check` and `csf-verify demo` write `report.html` by default, from the same findings as `findings.json` | Golden test |
| R2 | One file: all styles, scripts, charts and data are inside it; it references no other file and no URL to load | Test parses the HTML and finds no external `src`, `href` to a stylesheet or script, `@import` or `url()` to a remote address |
| R3 | Opening it makes no network request | Browser test with all network blocked records zero requests; a Content Security Policy in the file blocks any that slip in |
| R4 | The summary, the charts and the full findings list are readable with JavaScript turned off; filters, sorting, search and chart-to-table links work with it on | Browser tests with JavaScript on and off |
| R5 | Filter by Function, Category, severity, layer and rule; free-text search; sort by any column; the filtered count is always shown | Browser test on the example pack |
| R6 | Every finding has a detail view with cell location, cell text, outcome text, rule ID and rule source (document, locator, quote) | Golden test plus browser test |
| R7 | Each finding has a stable link (`report.html#finding-…`) that opens its detail, the same across reruns | Golden test |
| R8 | Same inputs and profile versions give a byte-identical file | Golden test, run twice |
| R9 | The page names the run: tool, profile and Core versions, input file names and SHA256 values | Golden test |
| R10 | Severity is shown by text and symbol as well as color; colors meet WCAG 2.1 AA contrast; everything works by keyboard | Automated accessibility scan in the browser test |
| R11 | Printing (or saving as PDF) gives the summary, charts and every finding with its detail, without the filter controls | Print-media snapshot test |
| R12 | Text from the analysis or sources can never run as code in the report | Test with a fixture that puts script tags and HTML in every cell |
| R13 | No "compliant" or "non-compliant" wording; extension and AI findings carry their labels; a report on NIST's Halverston files says the input is NIST's | Golden test |

Every later release keeps R1 to R13. v0.2 adds these two:

| # | Criterion | How it is checked |
| --- | --- | --- |
| R14 | Opens within 2 seconds and stays responsive with 5,000 findings | Browser test with a generated fixture |
| R15 | A dark theme follows the system setting and still meets R10 | Accessibility scan in both themes |

The browser version planned for v0.5 shows this same report, produced by the same code, for the
files the user picks in the page.

**Why not AI-generated UI.** We looked at frameworks where a language model writes the interface at
view time, such as OpenUI. They would add a model call to every report, a running cost, and pages
that differ from one run to the next, which breaks reproducibility and the "works offline with no
AI" rule. The report is generated by fixed templates instead.

## Profiles: baseline and extension

Rules live in versioned YAML profiles; the engine only provides check types (for example "allowed
status values" or "citation resolves") that a profile switches on and configures. Every rule carries
an ID, severity, and a source: NIST document, version and locator, or for an extension profile, the
document it comes from.

- `csf-2.0`: the Core and its identifiers. Always on.
- `sp1353-ipd`: the baseline, one file per use case, following NIST's full prompts exactly. On by default.
- `sp1353-ipd-abbreviated`: the shorter rule set of the PDF's slide prompts, for analyses made with those.
- Extension profiles: rules beyond NIST, such as an organization's own, labeled "Extension, not
  NIST guidance" on every finding they produce. Off unless named. None ships with the project: a
  profile of the maintainer's public comments to NIST was planned and dropped in v0.2, because NIST
  has not confirmed or rejected those comments.

When NIST finalizes SP 1353, a new `sp1353-final` profile ships and becomes the default; the IPD
profile stays for analyses made under the draft. Profiles follow semantic versioning, and
each report records the exact profile versions used. NIST's prompts name organization-specific
citation keys (UC3 uses the fictional bank's own keys, such as HCB-CBS-AC-04 and R-03), so a small
per-organization config file declares each run's citation keys; the profile supplies the default
patterns.

## Optional AI-assisted checks

All checks above run without any AI. An optional semantic layer asks a model one narrow question per
citation: does this source passage support this claim? It is off by default, needs an explicit flag
and a configured model, and its findings are labeled "AI-assisted, advisory" and never change a
deterministic result.

- **No provider lock-in:** one small internal interface with two adapters, any OpenAI-compatible
  endpoint (which also covers local models through Ollama or vLLM) and the Anthropic API.
- **Private by default:** a local model keeps the organization's documents on its own machine; the
  docs say plainly what leaves the machine with a hosted one.
- **Auditable:** each AI finding records the model, prompt version, the passage sent, and the answer;
  results are cached so a rerun is repeatable.
- **Measured:** the example pack includes labeled cases so users can see how often a given model
  agrees with the expected answer.

## Examples

**Device security lifecycle (built-in demo).** A fictional operator of a connected-device fleet,
with synthetic inventory, vendor patch policies, customer requirements, a risk register, an
AI-generated UC2 analysis with planted mistakes, and the expected report. It doubles as the
quick-start and the test fixtures.

| Planted mistake | Caught by |
| --- | --- |
| Wrong or outdated CSF identifiers | Baseline (Core validity) |
| Uncited claims | Baseline (citation required, no fabrication) |
| Support commitment conflicts with a vendor patch policy, missed by the AI | Grounding against the system of record |
| Untracked unknown presented as a known gap | Baseline in UC2 (Undetermined is distinct from Gap) |
| Open risk register item used as evidence of a control | Baseline in UC2 (risk register evidence rule) |

Support dates may come from [endoflife.date](https://github.com/endoflife-date/endoflife.date)
(MIT-licensed repository; its API is in beta). We take dates only and skip product descriptions,
which are adapted from Wikipedia under CC BY-SA. All content is synthetic or public.

**NIST's official SP 1353 example (Halverston Community Bank).** NIST's own fictional
organizational documents ship unmodified in their own folder, clearly credited as NIST's official
SP 1353 IPD example material with a link to the publication, and kept apart from csf-verify's own
Apache-2.0 content.

## Out of scope for v1

A hosted web platform, a standalone lifecycle tracker, generating CSF analyses (the tool checks
them, it does not write them), and paid services. Verifying the output of the AI-assisted evidence
and gap analysis tool on NIST's resources page is a roadmap item after v0.2.

## Decisions

- Name `csf-verify`; license Apache-2.0.
- Baseline: NIST's full prompts; abbreviated slide prompts as a second profile.
- Delivery: Python CLI and library first, then a client-side browser build (Pyodide). No hosted
  service; infrastructure cost is $0.
- Dec 11: the browser build moves to v0.5, before v1.0, so people who don't use a command line can
  run checks. It is served locally (`csf-verify ui`) while the repo is private and on GitHub Pages
  from v1.0. v0.3 is documentation and trust (user guide, privacy and security pages, validation
  showcase); UC1 moves to v0.4 and the AI layer to v0.6.
- Dec 3: the interactive, self-contained HTML report is a v0.1 requirement with acceptance
  criteria R1 to R13; the speed test (R14) and dark theme (R15) follow in v0.2. The outcome map is
  the main chart, with the per-Function bars above it as the quick summary. No AI-generated UI
  (OpenUI and similar set aside).
- NIST's Halverston files ship as a credited conformance example.

## Sources

- [NIST SP 1353 IPD publication page](https://csrc.nist.gov/pubs/sp/1353/ipd) and
  [PDF](https://nvlpubs.nist.gov/nistpubs/SpecialPublications/NIST.SP.1353.ipd.pdf), Aug 19, 2026
- Supplemental ZIPs: [Use Case 1](https://csrc.nist.gov/files/pubs/sp/1353/ipd/docs/UseCase1-GovernanceReview.zip),
  [Use Case 2](https://csrc.nist.gov/files/pubs/sp/1353/ipd/docs/UseCase2-CurrentStateProfile.zip),
  [Use Case 3](https://csrc.nist.gov/files/pubs/sp/1353/ipd/docs/UseCase3-TargetStateProfile.zip),
  [Organizational Documents](https://csrc.nist.gov/files/pubs/sp/1353/ipd/docs/UseCaseOrganizationalDocuments.zip)
- [CPRT data formats](https://csrc.nist.gov/projects/cprt/data-formats)
- [endoflife.date repository](https://github.com/endoflife-date/endoflife.date)
- [NIST Community-Submitted CSF 2.0 Resources](https://www.nist.gov/cyberframework/csf-20-resources-0)
