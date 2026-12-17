---
type: object
cluster: outputs
universe: live
status: verified
verified: 2026-12-17
commit: f0d670d
entity: src/csf_verify/outputs.py
description: findings.sarif and report.md - the machine-readable and plain-text renderings of the findings report.
---

# Text reports (SARIF, Markdown)

`findings.sarif` (SARIF 2.1.0, for code-scanning tools) and `report.md` (plain text for tickets
and diffs), both rendered from the [findings report](findings-report.md).

## Why this shape

Reviewers and pipelines want different things from the same findings; each format is one
function of one report, so they never drift apart.

## Shape

- Formats and file names: `src/csf_verify/outputs.py:14`, `:17`
- SARIF: `src/csf_verify/report/sarif.py:100`; rule docs links: `:20`
- Markdown: `src/csf_verify/report/markdown.py:37`

## Connected to

- **owns:** nothing
- **owned-by:** [findings report](findings-report.md)
- **joins:** `docs/rules/` (SARIF rule help links point there)
- **looks-like-but-is-not:** `findings.json` (the source, not a rendering)

## If you change this

- **Hits:** golden `findings.sarif` and `report.md` files, `tests/report/test_sarif.py`.
- **Does not hit:** the HTML report.

## Surfaces

| Surface | Role |
|---|---|
| code-scanning tools | read SARIF |
| reviewers | read Markdown |

## See

- Source: [outputs.py](../../../src/csf_verify/outputs.py)
