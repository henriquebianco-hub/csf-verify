---
type: object
cluster: outputs
universe: live
status: verified
verified: 2026-12-17
commit: f0d670d
entity: src/csf_verify/models.py
description: findings.json - the run block, counts, rules and findings that every other report is rendered from.
---

# Findings report

The whole result of a run (Python: `FindingsReport`), written as `findings.json`. Every other
output is a pure function of it, so `csf-verify report` can re-render from the JSON alone.

## Why this shape

One source for every format means the HTML and JSON can't disagree. Run metadata (tool and
profile versions, Core hash, input hashes, notices, rules not run) lives in its own block, so
findings stay free of timestamps.

## Shape

- `schema_version`, `run`, `summary`, `rules`, `findings`: `src/csf_verify/models.py:229`;
  `RunInfo`: `:196`
- Built at the end of `engine.run`: `src/csf_verify/engine.py:213`
- Serialized with sorted keys; the `ai` block is dropped when absent: `src/csf_verify/report/json.py:11`
- Schema: `schemas/findings.schema.json` (`scripts/gen_schemas.py`)

## Connected to

- **owns:** [finding](finding.md), `RunInfo`, `Counts`, `RuleInfo`
- **owned-by:** the engine
- **joins:** [HTML report](html-report.md), [text reports](text-reports.md), [annotated workbook](annotated-workbook.md)
- **looks-like-but-is-not:** the SARIF file, which is derived from it

## If you change this

- **Hits:** the schema, `schema_version`, every renderer, `csf-verify report` on old JSON,
  every golden `findings.json`.
- **Does not hit:** check types.

## Surfaces

| Surface | Role |
|---|---|
| CLI, browser page | write via `src/csf_verify/outputs.py:17` |
| scripts and CI of users | read |

## See

- Source: [models.py](../../../src/csf_verify/models.py)
