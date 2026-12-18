# Decisions - what was settled, and what is still open

Append new decisions with their date.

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
- Dec 18: splitting NIST's prompt by CSF Function (one call per Function, merged) is offered only
  as an opt-in workaround for local models whose context can't hold the whole answer. It is not
  NIST's method, so csf-verify never splits anything itself (it doesn't generate analyses) and
  labels any workbook with a "Prompt variant" sheet as a variant in every output.
