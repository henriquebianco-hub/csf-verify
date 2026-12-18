---
type: object
cluster: inputs
universe: live
status: verified
verified: 2026-12-17
commit: f0d670d
entity: src/csf_verify/models.py
description: The AI-generated analysis under review - a workbook (UC2, UC3) or a Word or Markdown report (UC1) - as rows.
---

# Analysis

The file being checked, read into `Analysis` with one `Row` per outcome. For UC1 the rows are
the report's per-Category subsections, with columns S (status) and E (evidence).

## Why this shape

Every check reads rows and cells, whatever the input format, so a Word report and a spreadsheet
go through the same checks. Rows keep sheet, row and column so every finding points at a cell.

## Shape

- `Analysis`: rows, optional source register, assumptions, sections, format, status matrix:
  `src/csf_verify/models.py:60`; `Row`: `:22`; `Section`: `:51`
- Workbook loader: `src/csf_verify/loaders/analysis.py:147`; document loader (docx, md):
  `src/csf_verify/loaders/document.py:331`; picked by the profile layout: `src/csf_verify/engine.py:143`
- Where columns are comes from the [profile](../rules/profile.md)'s `layout`, not code.
- `variant`: set from an optional "Prompt variant" sheet (`Variant | split-by-function`), which
  a runner adds when it split NIST's prompt by CSF Function. No check reads it; the engine turns
  it into a report notice and `RunInfo.analysis_variant`: `src/csf_verify/loaders/analysis.py`
  (`read_variant`), `src/csf_verify/engine.py` (`variant_notice`).

## Connected to

- **owns:** `Row`, `Section`, the AI's own [register entries](register-entry.md) and [assumption entries](assumption-entry.md)
- **owned-by:** the user (never modified; annotated copies are new files)
- **joins:** [citation](citation.md) (parsed from cells), [finding](../outputs/finding.md) (`Location`)
- **looks-like-but-is-not:** the [annotated workbook](../outputs/annotated-workbook.md)

## If you change this

- **Hits:** every check type, `AnalysisSummary` in reports, `tests/test_loaders.py`,
  `tests/test_uc1.py`, adversarial and regression tests on real model workbooks, golden files.
- **Does not hit:** sources, records, the Core.

## Surfaces

| Surface | Role |
|---|---|
| any AI tool | writes it |
| loaders | read it, from bytes (browser) or a path (CLI) |

## See

- Source: [models.py](../../../src/csf_verify/models.py)
