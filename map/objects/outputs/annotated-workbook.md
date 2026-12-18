---
type: object
cluster: outputs
universe: live
status: verified
verified: 2026-12-18
commit: 33731f9
entity: src/csf_verify/report/xlsx_annotate.py
description: A new copy of the analysis workbook with findings marked on their cells and listed on an added sheet.
---

# Annotated workbook

`<analysis>.annotated.xlsx`: a new copy of the input workbook with findings on their cells and a
"csf-verify findings" sheet. The input itself is never modified.

## Why this shape

Reviewers work in the spreadsheet. Writing a new file keeps the rule "never modify user inputs";
a fixed zip date keeps the bytes identical across runs.

## Shape

- `annotate`: `src/csf_verify/report/xlsx_annotate.py:208`; name: `:61`; findings sheet: `:132`
- Fixed timestamp for byte-identical output: `src/csf_verify/report/xlsx_annotate.py:58`, `:186`
- Only for `.xlsx` and `.xlsm` inputs: `src/csf_verify/outputs.py:24`

## Connected to

- **owns:** nothing
- **owned-by:** [findings report](findings-report.md) plus the [analysis](../inputs/analysis.md) bytes
- **joins:** `Location` cells of each [finding](finding.md)
- **looks-like-but-is-not:** the analysis

## If you change this

- **Hits:** golden `*.annotated.xlsx` files, `tests/report/test_xlsx_annotate.py`.
- **Does not hit:** UC1 (a Word report has no annotated copy).

## Surfaces

| Surface | Role |
|---|---|
| reviewers | open in a spreadsheet app |

## See

- Source: [report/xlsx_annotate.py](../../../src/csf_verify/report/xlsx_annotate.py)
