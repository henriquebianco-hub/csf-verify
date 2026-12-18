---
type: object
cluster: examples
universe: live
status: verified
verified: 2026-12-17
commit: f0d670d
entity: examples/nist-sp1353-halverston/NOTICE.md
description: NIST's own SP 1353 example files for a fictional bank, shipped unmodified and never presented as csf-verify's work.
---

# Halverston (NIST's example)

`examples/nist-sp1353-halverston/`: NIST's official SP 1353 IPD example material for the fictional
Halverston Community Bank, with a NOTICE that credits NIST.

## Why this shape

It is the material NIST's own prompts were written against, so it is the fairest test input.
It is NIST's work, outside the Apache-2.0 grant: never edit it, and any report on it must say the
input is NIST's.

## Shape

- Files and credit: `examples/nist-sp1353-halverston/NOTICE.md`
- Reports name NIST's inputs by SHA256: `src/csf_verify/report/known_inputs.json`, read at
  `src/csf_verify/engine.py:75`, `:207`

## Connected to

- **owns:** nothing (NIST owns it)
- **owned-by:** NIST
- **joins:** notices in the [findings report](../outputs/findings-report.md); the citation keys in NIST's prompts (`HCB-CBS-AC-04`, `HB AU-11`, `R-03`), which belong in an [org config](../rules/org-config.md)
- **looks-like-but-is-not:** the [example pack](example-pack.md), which is csf-verify's own

## If you change this

- **Hits:** do not change it. A new NIST release goes beside it, with `known_inputs.json` updated.
- **Does not hit:** golden files (no golden reports are kept for it).

## Surfaces

| Surface | Role |
|---|---|
| users | read |
| `tests/conftest.py`, `tests/test_loaders.py`, real-model regression tests | read |

## See

- Source: [NOTICE.md](../../../examples/nist-sp1353-halverston/NOTICE.md)
