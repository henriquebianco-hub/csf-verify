# Changelog

All notable changes to csf-verify. The format follows Keep a Changelog; versions follow semantic
versioning. Profiles carry their own versions, recorded in every report.

## [Unreleased]

### Added

- **Reproducible results (`reproducibility/`).** The seven saved answers from local models, a script
  that re-checks every saved AI answer and compares it with the findings recorded for each release,
  scripts to repeat the model runs, and a prompt for another AI to validate the results on its own.
  A [test plan](docs/test-plan.md) sets the claims, the number of runs and the pass conditions
  before the new runs start. The measured results page has the re-check of all ten answers.

## [1.3.1] - 2026-12-28

### Changed

- The README and the measured results page say who judged the findings on real AI output: Claude
  first, then the maintainer confirmed each one. They said "one person" before.

## [1.3.0] - 2026-12-19

### Added

- **NIST Privacy Framework 1.0 outcomes (known limitation F14).** CSF 2.0 Community Profiles can
  select Privacy Framework outcomes beside CSF outcomes: NIST's Genomic Data profile (IR 8467,
  second public draft) selects all 100 Privacy Framework 1.0 Subcategories, such as `ID.IM-P1`.
  Those rows were CSF Core ID errors, so a Target Profile built from that profile failed
  `--fail-on error`. csf-verify now bundles the Privacy Framework 1.0 Core (5 Functions, 18
  Categories, 100 Subcategories), built by `scripts/build_privacy_framework.py` from NIST's export
  in the Cybersecurity and Privacy Reference Tool, pinned with its SHA256 in
  `reference/nist-privacy-framework-1.0/`. A new always-on profile, `privacy-framework-1.0`
  (0.1.0), checks every row whose ID has the Privacy Framework shape (`ID-P`, `ID.IM-P`,
  `ID.IM-P1`): the ID exists (error), and the text matches (warning) and is word for word (info),
  as for CSF outcomes. The Use Case 3 `community-coverage` rule (both profiles, now 0.3.0) checks a
  community profile's Privacy Framework outcomes like its CSF ones. "CSF identifiers only" mode
  (`csf-ids.any`, now 0.2.0) also finds Privacy Framework IDs starting `CT.` and `CM.`. Reports
  name the snapshot and its SHA256 (`run.catalogs` in the JSON and SARIF, a line in the HTML and
  Markdown reports), show a Privacy Framework outcome's text, and group its findings as "Privacy
  Framework 1.0 outcomes".
- The UC3 example's community profile selects four Privacy Framework outcomes, and its Target
  Profile has rows for them, with four planted mistakes: an ID not in the Privacy Framework 1.0
  Core (`PR.DS-P9`), a paraphrased outcome text (`CT.DM-P1`), one changed word (`ID.IM-P2`) and a
  selected outcome with no row (`CT.DP-P2`). The clean UC3 example has all five rows, correct.

### Changed

- **Releases can no longer leave the docs site, page or docs on an older version.** The version
  is written in one place, `src/csf_verify/__init__.py` (`pyproject.toml` reads it).
  `scripts/bump_version.py X.Y.Z` dates the changelog, updates `CITATION.cff` and the milestone
  row, and regenerates the golden files and the screenshots. A test fails while any of these, the
  README roadmap or the release checklist still names an older release, and while the
  screenshots were taken from another version, page or example report
  (`docs/images/screenshots.json`). The docs site is built from the release tag (by hand: the
  latest release, never main), stops if the tag is not the package version, and after deploying
  checks that the live page reports it.
- `csf-2.0.core.id-valid` (profile `csf-2.0`, now 0.3.0) leaves IDs with the Privacy Framework
  shape to `privacy-framework-1.0.core.id-valid`. Rows from any other catalog (an organization's
  own, CSA CCM, CRI) are still CSF Core ID errors.
- Every report lists the `privacy-framework-1.0` profile, so all golden files changed; findings on
  CSF rows are unchanged.

## [1.2.1] - 2026-12-19

### Fixed

- **Browser page after an upgrade.** A browser that had the previous release's page cached could
  show the new page with the old styles, script and checker: the old version number, the cards
  of step 1 run together as one paragraph, each step number shown twice, and **Check another
  analysis** doing nothing. Every file the page loads is now named with its content hash, so a
  new release is always loaded whole, and the version is written into the page itself.
- **Check another analysis** now also clears the results, the status line and the bug-report
  link.

### Changed

- **The browser page has two tabs: Check an analysis and Report.** When the checks finish, the
  page switches to the Report tab, where the report fills the window instead of sitting in a box
  under the form. **Open in a new tab to print** gives the report a browser tab of its own, which
  prints like any page.

## [1.2.0] - 2026-12-19

### Added

- **Target Profiles checked against their community profile (`--community-profile`).** A new
  Use Case 3 rule, `community-coverage` (in both the full and abbreviated profiles, now 0.2.0),
  reads a community profile on NIST's draft CSF 2.0 Community Profile template, or a CSV with the
  same headers, and warns for each outcome it selects that the Target Profile leaves out (no row,
  or column C not yes), naming the community priority. An outcome is selected when its Priority is
  filled and is not "No" or "Not included"; a file with no priorities is read as a plain list.
  Outcome IDs from other catalogs are named in one finding and not checked. The rule is labeled
  "Extension, not NIST guidance". New generic check type `selection_covered`. The template is
  pinned with its SHA256 in `reference/nist-csf-2.0-community-profile/`. The browser page has a
  "Community profile" file picker for Use Case 3, and the UC3 example has a fictional community
  profile and one more planted mistake (`DE.CM-06` excluded although the community selects it).
- **Check the CSF identifiers in any file (`--use-case ids`).** For CSF work that did not come
  from an SP 1353 prompt, such as a gap analysis, an implementation plan or a vendor's template,
  csf-verify now checks only that every CSF outcome identifier in the file is in the CSF 2.0
  Core: made-up IDs, CSF 1.1 IDs (with where NIST moved them) and IDs from other catalogs. It
  reads .xlsx, .csv, .docx, .md, .txt and .json, reports the cell, line or paragraph, and says so
  when the file has no identifier at all. No SP 1353 rule runs in this mode. New profile
  `csf-ids.any`; new guide page "Check CSF identifiers in any file".

- **Three more checks from the full prompts (known limitation F8).** `sp1353-ipd.uc2`
  (now 0.2.0) warns when column G or H is more than 2 sentences (`gh-sentence-limit`; the
  prompt asks for "1–2 sentences"). `sp1353-ipd.uc3` warns when column Q separates two citation
  keys with anything but a semicolon (`q-citation-separator`; a comma between two keys of the same
  kind, as in the prompt's "HB AC-2, AC-6.5", is accepted), and when a Subcategory row targets
  more than `Low` although column Q cites no requirement or risk register entry and column S gives
  no reason (`l-low-when-unsourced`). New generic check types `sentence_limit`,
  `citation_separator` and `default_when_uncited`. Both examples gain a planted mistake for each.
  A check that policy citations name a section (`POL-xx §n`) was tried and left out: the three real
  Claude answers define one register key per section or name it in words, and it reported them.

### Changed

- **A friendlier browser page.** The three SP 1353 use cases are now cards that say what each
  analysis is and what file it comes in, with a note that they are kinds of analysis, not demos.
  Step 2 says plainly that it takes your own files: the analysis has a large drop box, each
  optional file says which checks it turns on, and every picked file is listed with a button to
  take it out. The example files sit in their own box marked as a demo. A line beside **Run the
  checks** says what will be checked, the HTML report is the first download, and **Check another
  analysis** starts again. Same checks, same outputs.
- **Absence statements that go on to a claim are warnings (known limitation F3).** In Use Case 2,
  a cell that begins with an absence ("No policy exists") and adds another clause with no
  citation was either an error (after a semicolon or full stop) or passed (after ", and"). Both
  are now reported by the new rule `absence-with-claim` as a warning; a cell that is one absence
  statement still needs no citation, and `citation-required` stays an error for other uncited
  claims.
- **Both Use Case 3 profiles read Assumptions note (a) the same way (known limitation F5).** The
  full profile now expects every row whose column N says "Best practice applied:", in any state,
  on the Assumptions & Evidence Gaps sheet, as the abbreviated profile already did. The rule is
  renamed `assumptions-cover-best-practice` (it was `assumptions-cover-not-addressed`), and the UC3
  example lists its Partially addressed best-practice rows there.
- **Headlines say SP 1353.** The README, docs home, CITATION title and browser page heading now
  say the full checks are for analyses made with SP 1353's use-case prompts.
- **The system map now covers movements and change impact.** `map/processes/` has a card each
  for a check run, the browser run, the AI pass, regenerating generated files and a release.
  `map/effects/CONTEXT.md` lists which cards to open for each kind of change, and what outside
  the repository depends on it (PyPI, the docs site, SARIF readers, users' CI).
  `map/_tools/cites.py` lists every card citation with the line it points at today. All 21
  object cards were re-checked against 1.1.0.
- **A release checklist (`docs/release-checklist.md`).** The README roadmap, item by item, for
  v1.2 to later, plus the steps every release follows. `publish.yml` already pointed to it.

## [1.1.0] - 2026-12-18

### Fixed

- **An empty sheet no longer counts as a part of the answer.** A workbook with an empty
  "Verification" sheet (or an empty source register or assumptions sheet) passed the
  `section_present` check, so a run that never wrote part 4 looked complete. The check now
  reports "The verification (part 4) ('Verification') sheet is empty", as it already did for an
  empty heading in a Word or Markdown report. Seen in a split-by-Function Qwen4 run.

### Added

- **Measured results page** (`docs/measured-results.md`): every run on real AI output so far,
  with the hand check of each finding. Three Claude models; qwen3.5:4b, qwen3.5:9b and
  gemma4:e4b through Ollama; Qwen4-35B-A3B with NIST's single prompt and with the prompt split
  by CSF Function (labelled as a variant, not NIST's method). The README's local-model table
  now has the numbers.

- **Runs of a split prompt are labelled as a variant.** When the analysis workbook has a
  "Prompt variant" sheet (`Variant | split-by-function`, as a runner writes when it sends NIST's
  prompt once per CSF Function so a small local model can finish), every output says so: a note
  at the top of the HTML and Markdown reports and the annotated workbook, a "Prompt variant" line
  in the run details, `run.analysis_variant` in `findings.json` and `analysisVariant` in SARIF.
  The note says plainly that this is not NIST's method: SP 1353 gives one prompt for the whole
  answer. The checks don't change. Runs without the sheet give byte-identical JSON as before.

- **Citation keys outside POL-xx, RR-xx and INT-xx** (Profile `sp1353-ipd.uc2` 0.1.5). A
  local model's source register defined bare keys ("SPEC", "RR") and cited them as
  `[SPEC §2.3]` and `[RR]`; those cells were reported as uncited assertions, and a Strength
  citing `[RR]` as lacking a practitioner source. A key the analysis's own register defines now
  counts as a citation where it appears in square brackets, of the kind its register entry
  names (policy, standard or procedure; risk register; interview). The new warning
  `citation-scheme` reports each such key once, at its first use, since part 1 of the prompt
  gives the POL-xx, RR-xx and INT-xx scheme. New check type `citation_scheme`; citation
  patterns take an optional `register_keys` block.

- **A system map for contributors and agents (`map/`).** One card per noun (profiles, rules,
  check types, inputs, outputs, the AI judge, the examples), each citing the code and saying what
  a change to it hits. `AGENTS.md` is the new short entry file; `CLAUDE.md` now points to it, and
  its rules, commands, how-tos and decisions moved unchanged to `map/_shared/`. The how-to for a
  new rule no longer sends fixtures to `tests/fixtures/`, which holds only real model output.
  Built with the icm-architect method (MIT tooling in `map/_tools/`).
- **A result line at the top of the report.** `report.html` and `report.md` open with one line
  that answers the reviewer's first question: "Do not rely on this analysis yet: 17 errors to
  resolve", "No errors. 3 warnings for the reviewer to look at", or "No errors or warnings from
  the checks that ran", which says it is not a compliance determination. Only baseline and
  extension findings decide it, as they decide the exit status; AI-assisted findings are
  advisory. Checks that did not run are named in it.
- **Report summary tiles a reviewer can act on:** rows (or Categories) with an error and checks
  not run sit beside the counts by severity, and AI-assisted findings when `--ai` ran.
- **"View as table" under the Function and rule charts**, for screen readers and for copying
  into audit notes. Works without JavaScript.
- **A theme button** (system, light, dark) in `report.html`. Dark still follows the system
  setting by default (R15).
- README: "use any AI, then verify" opening, screenshots, how it works, an "AI is optional"
  section with its benefits and risks, measured results on real model output, data sources,
  limitations and how to cite. `CITATION.cff` added. `scripts/make_screenshots.py` rewrites the
  README screenshots from the example report.
- **`csf-2.0.core.text-verbatim` (info).** Reports outcome text that is 90% or more similar to
  the Core text but not the same, and names the words that differ ("'identified' for
  'understood'"). A sweep of 34 public CSF 2.0 catalogs found one-word changes that alter an
  outcome and pass the 90% screen. NIST's template wording of GV.OC-04 is accepted. The
  `text-matches` warning now names the changed words too. Profile `csf-2.0` 0.2.0.
- **`sp1353-ipd.uc2.cited-section-exists` (error).** For a policy citation with a section, such
  as `POL-01 §7`, the analysis's own source register says which document `POL-01` is, and
  section 7 must exist in it. Local models (qwen3.5:4b, gemma4:e4b) copied the prompt's example
  locators ("POL-IS §2.1") into citations of NIST's Halverston Policy Handbook, whose headings
  are not numbered. The prompt asks for
  policies "cited to section granularity" and for answers that are "Source-grounded and
  traceable". It needs `--sources`; a key whose document the register does not make clear is
  not checked. No false alarm on the three Claude answers. Profile `sp1353-ipd.uc2` 0.1.4.
- Tests on real AI output: the three Claude workbooks for Use Case 2 run end to end as fixtures,
  and 16 kinds of mistake are planted into each real answer and must be caught. A malformed file
  in every input role must give an input error, never an internal error.

### Changed

- The roadmap moves up one minor version: the community profile coverage check is now v1.2,
  Privacy Framework outcomes v1.3, the reviewer report v1.4 and informative references v1.5.
- `report.html`: the run table and input file hashes moved from the summary to their own
  "Run and inputs" section after the finding details. They are unchanged and still printed.

### Fixed

- **A column headed "ID" dropped every row.** Any one- or two-letter header was read as a column
  letter, so an analysis whose first column was headed "ID" had no rows and reported all 106
  Subcategories missing. Only the template's own letters (A to S) count as letters now.
- **Typographic dashes in outcome IDs.** `GV.OC–01` (en dash, as Word's AutoFormat writes it),
  a non-breaking hyphen or a minus sign was read as the Category `GV.OC`. These dashes, and
  invisible zero-width characters or a byte order mark, are normalized before the ID is read.
- **A non-breaking space after the rating** (`Partial — ...` with U+00A0 before the dash) was
  reported as an invalid prefix. Any whitespace now ends the prefix.
- **Damaged source documents** (.docx, .pdf, .xlsx) stopped the run with an internal error. They
  are now a one-line input error naming the file.
- **Unreadable sources were silent.** A `.doc`, `.pptx` or image in the sources, or a scanned PDF
  with no text, was read as empty, so every citation to it looked made up. The report now names
  each such file in a note.
- **CSV files from Excel in other locales.** Semicolon-separated CSV (Excel's default in much of
  Europe and Latin America), tab-separated and UTF-16 "Unicode Text" files are read. A cell over
  128 KiB no longer stops the run, and text in an unknown encoding is an input error naming the
  file.
- **An empty `--register`** was accepted, so every citation read as unregistered. It is now an
  input error.
- **A risk register after a cover sheet** was missed: only a workbook's first sheet was read.
  The first sheet with an ID and a status column is used now.
- **Citation keys joined with "&" or in mixed case** (`INT-T&P`, `POL-Procurement`, from local
  models) were read as their first part (`INT-T`, `POL-P`), so a finding named a key the model
  never wrote, and a register listing `INT-T` hid an unregistered `INT-T&P`.
- A damaged workbook's error names the file (`... not a readable Excel workbook`).
- Tests: the privacy test no longer fails when the account is named `root`, and a golden
  workbook that differs now fails with a diff instead of `BadZipFile`.

- **Fewer false alarms on real AI output (Use Case 2).** Tested on three real model answers to
  NIST's Use Case 2 full prompt on NIST's Halverston files, 30 of csf-verify 1.0.2's 31 findings
  were false alarms and one was debatable (hand check in
  `tests/fixtures/real-model-output/hand-check.csv`).
  Profile `sp1353-ipd.uc2` 0.1.3 changes three rules:
  - `scope-fence-terms` looks for advice ("we recommend", "the bank should", "high priority"),
    not the bare words "remediation", "recommend" and "prioritize", which policies use too.
  - `open-risk-not-control` skips GV.RM-06 and ID.RA-03 to ID.RA-06. For those outcomes a risk
    register entry shows that a risk was recorded, not that a control works. The check type
    has a new `exempt_outcomes` parameter.
  - `citation-required` treats "Sources silent: ..." and "Neither ... nor ..." as absence
    statements, and accepts named risk keys such as `RR-METH`.

## [1.0.2] - 2026-12-12

### Fixed

- **Outcome ID followed by a full stop and text.** Since 1.0.1, a cell such as
  `GV.OC-01.The organizational mission` was read as one unknown ID and reported as not a CSF
  outcome identifier. A full stop now ends the ID unless a digit follows it (`GV.OC-01.1` is still
  not a CSF ID).
- **The source package's own tests pass.** `docs/CONTRIBUTING.md` links to `CLAUDE.md`, which was
  missing from the sdist, so one docs-link test failed when run from the sdist (since 1.0.0).
  The bug-report test reads `.github/ISSUE_TEMPLATE/`, which is now in the sdist too, and CI runs
  the sdist's whole test suite, not only the docs-link test.
- A malformed regular expression in `csf-verify.org.yaml` (in `citations` or
  `record_checks.claim_pattern`) is now a one-line input error with exit status 2, not a traceback.
- A user-supplied pattern that nests a quantifier inside a quantified group (for example
  `(a+)+`), or that is longer than 2,000 characters, is rejected when the config loads. Python's
  `re` has no timeout, and such a pattern can hang on one long cell.
- A workbook sheet with more than 200,000 rows is rejected with a clear error instead of being
  read; a formatting-only cell far below the data no longer makes the run exhaust memory.
- A newline now ends the citation exemption for "No ..." and "sources are silent" cells, so a
  claim on the next line is no longer exempt (the exemption still does not stop at "and" or a
  comma; see the known limitations).
- A workbook with formula cells that have no cached value is rejected with a clear error instead
  of reporting those cells as blank.
- The header row is detected from the template's column names, so a title row above the header is
  skipped instead of being read as the header and the real header as data.
- Use Case 3 reads the epistemic state from the start of Column N: prose that mentions
  "addressed" no longer satisfies the state check, and "not addressed" only counts as the first
  clause. The "Best practice applied:" and Assumptions cross-checks use the same rule.

### Added

- **Report a problem without sharing your files.** `csf-verify check --report-bug` writes
  `bug-report.json` next to the reports: the tool and profile versions, every finding's rule ID
  and cell, and the shape of the analysis (outcome IDs, status words from the prompt, citations
  masked as `AAA-99 §9.9`, everything else as `<text, 84 chars, 14 words>`), with no file names,
  cell text, headings, messages or error messages. It is written even when the check stops with
  an error, and then says where in csf-verify the error surfaced (for example
  `TableError at loaders/tabular.py:_read_xlsx`). The browser page offers the same file under
  **Download a bug report**. A new GitHub issue form asks for it, and a new
  [Reporting a problem](https://henriquebianco-hub.github.io/csf-verify/guide/reporting-a-problem/)
  page explains it.
- **Known limitations page.** Every audit finding that is still open, what it does, what to do
  about it when reviewing a report, and the plan for it.
- Regression tests for the audit findings and corner cases (`tests/regressions/`) and property-based
  tests for the ID, prefix, word-count, citation and fuzzy helpers (`tests/property/`).
  `hypothesis` is a development dependency.
- Adversarial workbook/CSV matrix (merged cells, hidden sheets, formulas, Unicode, error values,
  dates, duplicate IDs, long cells, blank headers, title rows), boundary tests for word limits,
  thresholds, row sets and record messages, encoding tests, and a CSV-vs-XLSX differential.
- A Core snapshot test: the vendored data is pinned to the CPRT export's SHA-256 and every
  Function, Category and Subcategory text matches the export; 134 current and 91 withdrawn elements.
- A CI `release` job: builds the wheel and sdist, `twine check`, installs the wheel and smoke-tests
  `--version`/`demo`, and runs the sdist's whole non-browser test suite.
- A locator-aware quote test: every rule's quote must appear in the prompt section its source
  locator names (Context, Objective, Style, Tone, Audience or Response), not merely somewhere in
  the prompt. A regex-safety test also checks every shipped and example pattern.
- A coverage guard: every rule in every profile appears in its generated rule page, and the
  known-limitations page lists the prompt requirements that have no check (F8).
- The known-limitations page now records the formula-cell (P3) and title-row (P4) loader cases.
- Mutation testing: a focused `mutmut` session on `word_limit.py` killed all 40 mutants. Two
  initially survived because the tests checked the count but not the finding's column and
  evidence; both are asserted now. `[tool.mutmut]` records the optional configuration and
  CONTRIBUTING explains how to run it.

### Changed

- Profiles `sp1353-ipd.uc2`, `sp1353-ipd-abbreviated.uc2` and `sp1353-ipd.uc3` move to version
  0.1.2. The known-limitations page drops the fixed Use Case 3 state item (F4) and describes the
  formula-cell and title-row behaviour as it now works.

## [1.0.1] - 2026-12-12

Fixes from an independent review of v1.0.0. Profiles `sp1353-ipd.uc2`, `sp1353-ipd.uc3`,
`sp1353-ipd-abbreviated.uc2` and `sp1353-ipd-abbreviated.uc3` move to version 0.1.1.

### Fixed

- **IDs from other catalogs read as CSF Categories.** A Privacy Framework ID such as `ID.IM-P1`
  was read as the CSF Category `ID.IM`, so the row passed the Core ID check and, in a
  Subcategory-only analysis, was left out of the row checks with only a text warning. The whole
  ID is now read, and the Core ID check reports it as not a CSF outcome identifier.
- **Combined Current and Target workbooks.** NIST's template keeps both halves on one sheet, and
  the Use Case 3 prompt expects a current-state assessment may already be there. Checking such a
  workbook gave one warning per cell of the other half (hundreds of findings). When more than 10
  rows hold content in the columns a use case leaves untouched, csf-verify now reports one
  sheet-level warning that says the content may predate the AI pass. A few stray cells are still
  reported one by one.
- **Column H needs text after its prefix (Use Case 2).** A cell reading only `Gap` or
  `Undetermined` passed every check. The prompt's format is a prefix followed by 1-2 sentences, so
  a bare prefix is now an error for every prefix, not only `Not applicable`.
- **Uncited claims after "No" or "sources are silent".** Any cell that began with "No" or "None",
  or mentioned that the sources are silent, was exempt from the citation check, even when it went
  on to make a claim ("No documented requirement exists; staff patch monthly."). The exemption
  now stops at the first semicolon, full stop, question or exclamation mark, or "but": a cell
  that says something after one of those must cite. A claim joined to the absence with "and" or
  a comma ("No policy exists, and staff patch monthly.") is still exempt, so review such cells by
  hand. A two-clause absence ("No policy exists; practice is unverified.") now needs a citation.
- **Citation checks without citation keys are listed under Checks not run.** Without declared
  keys (Use Cases 1 and 3, or Use Case 2 with your own keys), citation checks found nothing and
  passed silently. They are now listed under **Checks not run** with
  `citations in --org-config`.

### Changed

- The `records-agree` rules (claims compared with your system of record) are now labeled
  **Extension, not NIST guidance**: NIST's prompts do not ask for this comparison. Rule IDs and
  severity are unchanged. A rule in a profile can now set its own `layer`.
- Documentation: the CSF Core rule no longer says the Core comes from the template (it has come
  from the CPRT export since 1.0.0); the validation page says how many rule quotes are
  machine-checked, instead of claiming all; the inputs guide says Use Case 2 needs your citation
  keys when your documents are not cited as `POL-`, `RR-` and `INT-` IDs.
- The FAQ and the blank-cell rules now say where the SP 1353 prompts and NIST's Organizational
  Profile template differ (excluded outcomes, column Q) and that csf-verify follows the prompt.

## [1.0.0] - 2026-12-11

First public release. The repository, documentation site and hosted browser page are public, and
the package is on PyPI (`uv tool install csf-verify`).

### Changed

- The CSF 2.0 Core is now built from NIST's official CSF 2.0 Reference Tool (CPRT) export, pinned
  in `reference/nist-csf-2.0/`, instead of the Organizational Profile Template. All 134 outcome
  texts are unchanged; the CSF Core SHA256 in reports changes.
- An outdated identifier now says where it went: a withdrawn CSF 1.1 element gives NIST's reason
  ("PR.IP-12 is a CSF 1.1 identifier that CSF 2.0 withdrew: incorporated into ID.RA-01,
  PR.PS-02"), and CSF 1.1 numbering names the CSF 2.0 outcome ("ID.AM-1 ... is ID.AM-01").
- Wording: csf-verify runs checks derived from SP 1353's three use cases and the CSF 2.0 Core. It
  no longer calls them "SP 1353 rules": SP 1353 is a draft guide with example prompts.
- `csf-verify demo` is now an ordinary `csf-verify check`: it copies the example files to
  `OUT/example-files/`, prints the exact command and runs it, so you can open the files and rerun
  or change the command. `--clean` uses the corrected analysis. The output is unchanged.
- The browser page's example button now loads the example's files into the file pickers, and
  **Run the checks** checks them like any other files.

### Added

- `csf-verify examples --out FOLDER` copies the example files, with the commands to check them.
- `csf-verify --version`.
- User guide page on the 16 NIST CSF 2.0 Community Profiles: which ones csf-verify checks as they
  are, and which add outcomes from other catalogs, with a dated, reproducible record
  (`scripts/review_community_profiles.py`).

### Fixed

- A CSF 1.1 Subcategory ID such as `ID.AM-1` was read as its Category (`ID.AM`) and passed the ID
  check; it is now read whole and reported.
- GV.OC-04 outcome text now follows the CSF 2.0 (NIST CSWP 29): "external stakeholders". NIST's
  Organizational Profile Template v1.0 drops "external"; analyses using that wording still pass.
  The CSF Core SHA256 in reports changes accordingly.
- Windows: text read as UTF-8 everywhere; text files checked out with LF; the browser page no
  longer binds a port that another program is using.

## [0.6.0] - 2026-12-11

### Added

- Optional AI-assisted checks (`--ai`), off by default. For each citation that points to a
  specific passage, csf-verify finds the passage in your sources and asks a model whether it
  supports the claim. *Does not support* is a warning and *supports only part* is info, in the new
  `ai-advisory` layer (profiles `ai-advisory.uc1/uc2/uc3`). Each finding quotes the passage sent
  and the model's reason. AI findings never change a deterministic finding and never decide the
  exit status.
- Providers: Ollama or any OpenAI-compatible server (local by default, `localhost:11434`), and
  Anthropic. Hosted providers use your own API key, read only from the environment and never
  written anywhere. `--ai-provider`, `--ai-model`, `--ai-endpoint`, `--ai-limit`,
  `--ai-cache/--no-ai-cache`; `CSFV_AI_*` environment variables.
- Answers are cached in `.csf-verify-cache/ai.sqlite`, so a rerun asks nothing again.
- `csf-verify ai eval`: agreement of a model with 33 labelled cases on the example's sources.
  Measured on a CPU-only laptop: `qwen3.5:4b` and `gemma4:e4b` each agree on 91%, with no false
  alarms (see the guide page).
- With the `ollama` provider, the model's "thinking" is off by default
  (`{"reasoning_effort": "none"}`). With thinking on, a small model on a CPU took about 40 seconds
  per question and often ran out of tokens before answering. A reply that is cut off now says so.
- Reports record the model, prompt version and number of questions in the run table, and the JSON
  report in `run.ai` (only when `--ai` is used, so other reports are unchanged).
- User guide page "Optional AI-assisted checks"; the privacy page lists exactly what is sent.

### Changed

- The AI layer uses the standard library (`urllib`, `sqlite3`): no new dependency.

## [0.5.0] - 2026-12-11

### Added

- Browser page (`csf-verify ui`). Pick the analysis and your files, select **Run the checks**, and
  read the report in the page or download every output (HTML, Markdown, JSON, SARIF, annotated
  workbook). It runs csf-verify's own Python code in the browser through Pyodide 314.0.8, so the
  findings and files are byte-for-byte those of `csf-verify check`, and the files you pick are not
  uploaded anywhere. The page is served from your computer only (127.0.0.1); it downloads Pyodide
  from cdn.jsdelivr.net, or from a local folder with `--pyodide-dir` (see
  `scripts/fetch_pyodide.py`) for use without internet. `--out` writes it as a static site.
- Launchers `csf-verify-ui.cmd` (Windows) and `csf-verify-ui.sh` (macOS, Linux): they find uv or
  Python 3.11+, install csf-verify on first run, and open the page; without Python they link to
  python.org and uv.
- User guide page "Use the browser page"; privacy page section on the browser page.

### Changed

- RapidFuzz is no longer a dependency. `csf_verify.fuzzy` computes the same similarity scores in
  pure Python (tests compare it with RapidFuzz), so every finding is unchanged.
- `write_reports` now uses `outputs.render_outputs`, which returns each output as bytes; the
  example inputs moved to `csf_verify.examples`.

## [0.4.0] - 2026-12-11

### Added

- Use Case 1 (Governance Review). csf-verify now reads a written report in Word (`.docx`) or
  Markdown (`.md`): it finds the six sections by their headings, one subsection per GOVERN
  Category with its `Status:` line and evidence, and the status matrix in the appendix. Findings
  point to the section and part, and in Markdown to the line.
- Profiles `sp1353-ipd.uc1` (21 rules, full prompt) and `sp1353-ipd-abbreviated.uc1` (14 rules,
  slide prompt). They check the sections and what each must cover, the six Categories in order,
  the status vocabulary, that evidence cites document and locator, that a Not addressed Category
  cites nothing, that the status matrix agrees with the body and has a legend, and (as warnings)
  maturity scores, benchmarks and remediation advice.
- New check `citation_in_sources`: every cited section, control or risk exists in the source
  documents, which catches locators an AI made up. New check `matrix_matches` for summary status
  tables. `row_set`, `prefix_constraint`, `citation_required`, `citation_kinds_declared` and
  `forbidden_terms` gained options the UC1 rules use.
- Use Case 1 example with 12 planted mistakes (`examples/device-lifecycle/uc1/`,
  `csf-verify demo --use-case uc1`) and a clean version in Word and Markdown.
- `--sources` takes a folder or a file and can be repeated. Source documents can also be CSV or
  Excel files.
- `findings.json` records the analysis format (`run.analysis.format`: workbook, docx or markdown).

## [0.3.0] - 2026-12-11

### Added

- Privacy page (`docs/PRIVACY.md`) in plain language, with tests that back its promises: no networking
  code outside the planned AI adapters, and no user name, computer name, folder path or time in any
  output.
- Security policy, contributing guide and code of conduct.
- User guide (`docs/guide/`): purpose and benefits, installation, quick start, preparing inputs,
  reading the report, troubleshooting and FAQ. A test checks every relative link and heading
  anchor in the user-facing docs.
- Validation page (`docs/validation.md`), generated from the repository: every rule with its NIST
  quote, where it fires in the examples and the unit tests for its check type; every report
  requirement (R1 to R15) and privacy promise with the tests that enforce it; links to NIST's
  template, prompts and example files. A test fails when the page is stale.
- Docs site built with Zensical (`zensical.toml`): home page, user guide, validation page, rule
  reference, trust pages and design docs. CI builds it in strict mode (broken links or anchors
  fail) and keeps it as a downloadable artifact; it is published from v1.0, when the repository
  goes public. The site loads no web fonts, analytics or trackers. The privacy, security,
  contributing and code of conduct pages moved into `docs/` (GitHub still finds them there).
- Clean examples (`examples/device-lifecycle/clean/`): the UC2 and UC3 example analyses with every
  planted mistake corrected. Tests assert zero findings, no skipped checks and byte-identical
  golden reports.

### Changed

- Rules that need an input that wasn't given (for example `--risk-register` or a records file)
  are now listed under "Checks not run" in the HTML and Markdown reports, in `findings.json`
  (`run.not_run`), in the SARIF invocation's notifications and on the annotated workbook's
  findings sheet, each with the option that would turn it on. Before, they were skipped silently.
- `csf-verify check` explains a problem with the input files in one message (with a pointer to the
  troubleshooting guide) and exits with status 2, instead of printing a Python traceback. Unknown
  `--use-case` and `--prompt-variant` values are rejected up front.
- Roadmap: v0.3 is documentation and trust, Use Case 1 moves to v0.4, a browser web interface
  moves from after v1.0 to v0.5, and the AI-assisted checks move to v0.6.

## [0.2.0] - 2026-12-11

### Added

- Profile `sp1353-ipd.uc3` 0.1.0 (24 rules), following NIST's SP 1353 IPD Use Case 3 full prompt:
  all 134 rows, the columns to fill and leave untouched, Target Priority values and the Mandatory
  floor, Target CSF Tier on Function and Category rows only, the epistemic state and
  "Best practice applied:" label in column N, citations only in column Q and in order, word
  limits, role titles, tone, and the Assumptions & Evidence Gaps sheet with sections (a) to (e).
  Every quote is tested against the reference file.
- Seven generic check types: `text_pattern`, `citation_absent`, `citation_order`,
  `citation_kinds_declared`, `cited_record_value`, `list_items`, `section_mentions`. Rows can be
  selected at the new `rollup` level (Function and Category rows); `cross_reference` can find
  outcome IDs anywhere in a section (`match: text`).
- Profiles `sp1353-ipd-abbreviated.uc2` (9 rules) and `sp1353-ipd-abbreviated.uc3` (8 rules) for
  analyses made with NIST's abbreviated slide prompts, selected with
  `--prompt-variant abbreviated`. They are separate rule sets that quote only the abbreviated
  prompt files: no Undetermined prefix in UC2, citations inline in column N and notes (a) to (c)
  in UC3.
- `findings.sarif` (SARIF 2.1.0), written by default by `check` and `demo` and by `report` from a
  saved findings.json. Rules carry their source and help text; results keep the finding ID as a
  fingerprint, the spreadsheet row as the line, and the sheet, cell and outcome as logical
  locations. Extension and AI findings are labeled.
- Annotated workbook (`<analysis>.annotated.xlsx`), written by default by `check` and `demo`, and
  by `report --analysis`: a new copy of the analysis with cells filled by their most severe
  finding, a "csf-verify findings" column on the table and a "csf-verify findings" sheet listing
  every finding. The input file is never modified; cell text is always stored as text, never as
  a formula; output bytes are deterministic.
- Use Case 3 example (`examples/device-lifecycle/uc3/`) with 24 planted mistakes, a requirements
  file and golden reports; `csf-verify demo --use-case uc3` runs it.
- HTML report dark theme that follows the system setting (R15), with the charts, tints and focus
  ring checked for WCAG AA contrast in both themes and an axe scan in each. Print stays light.
- HTML report speed with 5,000 findings (R14): off-screen table and details are not laid out
  until scrolled to, the findings markup has no whitespace between rows and cells, and the
  filters touch only rows whose state changes (search is debounced on large reports). A
  generated 5,000-finding report opens in about 1.2 s in the browser test (limit 2 s).

## [0.1.0] - 2026-12-03 (not tagged)

### Added

- Python package and CLI: `check`, `demo`, `report`, `profiles list`, `rules explain`.
- CSF 2.0 Core snapshot (IDs and outcome text from columns A-B of NIST's Organizational Profile
  Template v1.0, with SHA256), until the CPRT export URL is confirmed.
- Profiles `csf-2.0` 0.1.0 (2 rules) and `sp1353-ipd.uc2` 0.1.0 (20 rules), following NIST's
  SP 1353 IPD Use Case 2 full prompt. Every quote is tested against the reference file.
- 17 generic check types; NIST specifics come from profile parameters.
- Loaders for XLSX and CSV analyses (including the source register, assumptions and verification
  parts), the organization's source register, sources (Markdown, TXT, DOCX, PDF), risk register and
  system of record. Every loader accepts bytes.
- Organization config `csf-verify.org.yaml` (assessment date, citation patterns, risk register
  columns, declared record checks).
- Reports: `findings.json` (with schema), `report.md`, and a self-contained interactive
  `report.html` meeting acceptance criteria R1-R13.
- Device security lifecycle example pack with 20 planted mistakes and golden reports.
- JSON Schemas for profiles, findings and the organization config; generated rule reference in
  `docs/rules/`.
