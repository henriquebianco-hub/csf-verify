---
type: object
cluster: outputs
universe: live
status: verified
verified: 2026-12-18
commit: 33731f9
entity: src/csf_verify/models.py
description: One problem a rule found at one place in the analysis, with a stable ID, severity and layer.
---

# Finding

One result of one rule at one location (Python: `Finding`). Its `layer` (baseline, extension,
ai-advisory) is not a level of the CSF Core.

## Why this shape

Reports must be byte-identical for the same inputs, and a reviewer must be able to link to a
finding across runs. So the ID is a hash of rule, sheet, cell and outcome, never a counter or a
time; and the layer keeps NIST-derived, csf-verify's own and AI-advisory results apart.

## Shape

- `id`, `rule_id`, `severity`, `layer`, `location`, `message`, `evidence`, `rule_source`:
  `src/csf_verify/models.py:126`; `Location`: `:106`
- Stable ID: `src/csf_verify/models.py:137`; built by `CheckContext.finding`: `src/csf_verify/checks/context.py:71`
- Sorted by Function, row, Core order, severity, rule: `src/csf_verify/engine.py:84`; duplicates
  dropped: `:105`

## Connected to

- **owns:** `Location`
- **owned-by:** [findings report](findings-report.md)
- **joins:** [rule](../rules/rule.md), [analysis](../inputs/analysis.md) cells
- **looks-like-but-is-not:** a "not run" entry (`RuleNotRun`), which is a rule that lacked an input

## If you change this

- **Hits:** `schemas/findings.schema.json`, every renderer (JSON, SARIF, Markdown, HTML, annotated
  workbook), the browser page, all golden files, `tests/test_golden.py` stable-ID test.
- **Does not hit:** profiles, loaders.

## Surfaces

| Surface | Role |
|---|---|
| reviewers | read in every report |
| code scanning tools | read via SARIF |

## See

- Source: [models.py](../../../src/csf_verify/models.py)
