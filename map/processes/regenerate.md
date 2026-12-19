---
type: process
status: verified
verified: 2026-12-18
commit: 33731f9
description: The scripts that rebuild generated files - golden reports, rule docs, validation page, schemas, Core snapshot, example workbooks.
consumes: [../objects/rules/profile.md, ../objects/rules/core-snapshot.md, ../objects/examples/example-pack.md]
produces: [../objects/examples/golden-files.md]
---

# Regenerate

The `scripts/` that rebuild every generated file. Tests fail when a generated file is stale, so
a change to its source is not done until the script has run.

## Input → Movement → Output

A change to profiles, models, the Core source or the example generators leaves a generated file
stale. The matching script rewrites it from its source. A test compares the committed file with
what the script would write.

## Why this shape

"Generated files are never hand-edited": the source stays the one home of each fact, and the
docs can never disagree with the rules.

## Steps

| Changed | Run | Rewrites | Test that catches a stale file |
|---|---|---|---|
| a profile | `scripts/gen_rule_docs.py`, `scripts/gen_validation.py` | `docs/rules/`, `docs/validation.md` | `tests/test_schemas.py:58` |
| a model or check params | `scripts/gen_schemas.py` | `schemas/` | `tests/test_schemas.py:18` |
| findings, messages or report layout (deliberately) | `scripts/update_golden.py` | every `expected/` | `tests/test_golden.py:31` |
| `reference/nist-csf-2.0/` | `scripts/build_core.py` | `src/csf_verify/core/data/csf-2.0.json` | `tests/test_core_snapshot.py` |
| `reference/nist-privacy-framework-1.0/` | `scripts/build_privacy_framework.py` | `src/csf_verify/core/data/privacy-framework-1.0.json` | `tests/test_core_snapshot.py` |
| an example generator | `scripts/make_device_lifecycle_*.py` | example workbooks and reports | golden tests |

Commands: [commands](../_shared/commands.md).

## If you change this

- **Hits:** the matching test above; a golden rewrite must be explained in the commit message.
- **Does not hit:** runtime behavior.

## Surfaces

| Surface | Role |
|---|---|
| contributors | run before calling work done |

## See

- Objects: [golden files](../objects/examples/golden-files.md), [profile](../objects/rules/profile.md)
- Source: [update_golden.py](../../scripts/update_golden.py)
