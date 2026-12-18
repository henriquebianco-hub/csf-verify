---
type: object
cluster: inputs
universe: live
status: verified
verified: 2026-12-18
commit: 33731f9
entity: src/csf_verify/models.py
description: One source register line (ID, title, path) - from the AI's part 1 sheet or the organization's register.csv.
---

# Register entry

One line of a source register (Python: `RegisterEntry`). Two registers produce the same type:
the analysis's own (UC2 part 1, POL-xx / RR-xx / INT-xx) and the organization's `register.csv`
(`--register`). Neither is the organization's risk register, which is read as [records](record.md).

## Why this shape

Citations name register IDs; the register says which document an ID is. Comparing the AI's
register with the organization's catches invented or misnamed sources.

## Shape

- `id`, `title`, `path`, `type`, `row`: `src/csf_verify/models.py:35`
- AI's register parsed from its sheet: `src/csf_verify/loaders/analysis.py:135`
- Organization register (needs id, title, path): `src/csf_verify/loaders/register.py:9`

## Connected to

- **owns:** nothing
- **owned-by:** [analysis](analysis.md) or the user
- **joins:** [citation](citation.md), [source](source.md)
- **looks-like-but-is-not:** a risk register row ([record](record.md))

## If you change this

- **Hits:** `citation_resolves`, `register_matches_sources`, `citation_in_sources` (which
  document a cited section is in), the UC2 golden files, `examples/device-lifecycle/register.csv`.
- **Does not hit:** UC1 checks.

## Surfaces

| Surface | Role |
|---|---|
| check types | read |

## See

- Source: [models.py](../../../src/csf_verify/models.py)
