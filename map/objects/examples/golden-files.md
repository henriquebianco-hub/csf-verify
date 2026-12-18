---
type: object
cluster: examples
universe: live
status: verified
verified: 2026-12-18
commit: 33731f9
entity: scripts/update_golden.py
description: The expected/ reports for each example; tests require byte-identical output, rewritten only on deliberate change.
---

# Golden files

The `expected/` folders under `examples/device-lifecycle/` (and `uc1/`, `uc3/`, `clean/`): the
exact reports each example must produce.

## Why this shape

Byte-identical output is a rule. Golden files make any change to findings, messages or layout
visible in a diff, and the rewrite script makes that change a deliberate, explained act.

## Shape

- Rewritten by `scripts/update_golden.py` (deliberate changes only; unsets `SOURCE_DATE_EPOCH`)
- Compared by `tests/test_golden.py:31` (UC2), `:187` (UC3); byte-identical reruns: `:40`

## Connected to

- **owns:** nothing
- **owned-by:** [example pack](example-pack.md)
- **joins:** every output type ([findings report](../outputs/findings-report.md), [HTML](../outputs/html-report.md), [text reports](../outputs/text-reports.md), [annotated workbook](../outputs/annotated-workbook.md))
- **looks-like-but-is-not:** `tests/fixtures/real-model-output/` (real model inputs, not expected outputs)

## If you change this

- **Hits:** the golden tests; the commit message must explain why.
- **Does not hit:** anything at runtime.

## Surfaces

| Surface | Role |
|---|---|
| tests | read |
| `scripts/update_golden.py` | writes |

## See

- Source: [update_golden.py](../../../scripts/update_golden.py)
