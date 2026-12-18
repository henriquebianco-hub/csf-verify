---
type: process
status: verified
verified: 2026-12-18
commit: 33731f9
description: csf-verify check - load the inputs, run every rule, write the reports and set the exit status.
consumes: [../objects/inputs/analysis.md, ../objects/inputs/source.md, ../objects/inputs/register-entry.md, ../objects/inputs/record.md, ../objects/rules/org-config.md, ../objects/rules/profile.md, ../objects/rules/core-snapshot.md]
produces: [../objects/outputs/findings-report.md, ../objects/outputs/html-report.md, ../objects/outputs/text-reports.md, ../objects/outputs/annotated-workbook.md]
---

# Check run

`csf-verify check` (and `csf-verify demo`, which runs the same command on the example pack).

## Input → Movement → Output

Files from the command line become `RunInputs`. The engine merges the profiles, loads every
input, runs each rule's check type and builds one findings report. The CLI renders the selected
formats from that report and exits 1 if a non-advisory finding meets `--fail-on`.

## Why this shape

The engine takes bytes and returns a report, with no paths and no clock, so the browser page and
the golden tests run exactly the same code and get byte-identical output. The CLI does only I/O.

## Steps

1. Check options, build `RunInputs`: `src/csf_verify/cli.py:226`, `src/csf_verify/engine.py:50`
2. With `--ai`, attach a judge (needs `--sources`); see [AI pass](ai-pass.md).
3. Load org config, pick and merge profiles (`csf-2.0` + baseline + `--profile` + `ai-advisory`),
   apply citation overrides: `src/csf_verify/engine.py:153`
4. Load the analysis by layout (workbook or document), sources, registers, records into a
   `CheckContext`: `src/csf_verify/engine.py:164`
5. Run every rule; record rules that lacked an input as not run: `src/csf_verify/engine.py:197`
6. Sort and dedupe findings, hash inputs, add notices, count: `src/csf_verify/engine.py:236`
7. Render and write outputs: `src/csf_verify/cli.py:166`, `src/csf_verify/outputs.py:17`
8. Exit status (AI findings never count): `src/csf_verify/cli.py:182`. Input problems exit 2
   with one line: `src/csf_verify/cli.py:120`

## If you change this

- **Hits:** the browser run (same engine), golden files, `tests/test_cli.py`, `tests/test_demo.py`,
  exit-status docs in `docs/guide/reading-the-report.md` and CI pipelines of users who rely on it.
- **Does not hit:** check type logic, profile content.

## Surfaces

| Surface | Role |
|---|---|
| reviewers, CI pipelines | run it |
| `csf-verify report` | re-renders step 7 from a saved `findings.json` |

## See

- Objects: [analysis](../objects/inputs/analysis.md), [profile](../objects/rules/profile.md), [findings report](../objects/outputs/findings-report.md)
- Source: [engine.py](../../src/csf_verify/engine.py)
