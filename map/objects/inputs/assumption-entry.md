---
type: object
cluster: inputs
universe: live
status: verified
verified: 2026-12-17
commit: f0d670d
entity: src/csf_verify/models.py
description: One row of the analysis's Assumptions table, naming an outcome the AI could not settle.
---

# Assumption entry

One row of the Assumptions sheet (Python: `AssumptionEntry`), from the analysis itself or from
`--assumptions`. UC2 asks it to list every Undetermined and not-observed row.

## Why this shape

The prompt makes the AI say where it is unsure. Cross-checking the list against the rows finds
uncertainty the AI hid.

## Shape

- `outcome_id`, `text`, `row`: `src/csf_verify/models.py:45`; parsed: `src/csf_verify/loaders/analysis.py:129`

## Connected to

- **owns:** nothing
- **owned-by:** [analysis](analysis.md)
- **joins:** `cross_reference` check type
- **looks-like-but-is-not:** the Assumptions sheet as a whole, which `section_present` checks exists

## If you change this

- **Hits:** `cross_reference` rules in the UC2 and UC3 profiles, their golden files.
- **Does not hit:** UC1.

## Surfaces

| Surface | Role |
|---|---|
| check types | read |

## See

- Source: [models.py](../../../src/csf_verify/models.py)
