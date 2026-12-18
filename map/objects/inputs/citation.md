---
type: object
cluster: inputs
universe: live
status: verified
verified: 2026-12-18
commit: 18a2a6b
entity: src/csf_verify/checks/context.py
description: A reference to a source found in a cell, such as "POL-01 §7", parsed with the profile's patterns.
---

# Citation

A match of one of the run's citation patterns inside a cell (Python: `Citation`). It carries
kind, target ID and optional locator, plus the cell it came from. With the patterns'
`register_keys` block (UC2), a key the analysis's own source register defines outside the
patterns ("SPEC", "RR") is a citation too where it appears in square brackets, with
`in_scheme: false` and the kind its register entry's words name.

## Why this shape

"An uncited assertion is a fabrication": most UC2 and UC3 rules are about citations. Patterns
are data (profile plus org overrides), so new citation keys need no code.

## Shape

- Fields: `raw`, `kind`, `target_id`, `locator`, `column`, `row`, `in_scheme`: `src/csf_verify/models.py:77`
- Register keys outside the patterns: `RegisterKeysSpec` in `src/csf_verify/profiles/__init__.py`,
  read by `parse_register` (`src/csf_verify/loaders/analysis.py`) and `CheckContext._register_key_citations`
- Parsed on demand by `CheckContext.citations_in`, in text order: `src/csf_verify/checks/context.py:112`
- A pattern needs a named group `id`: `src/csf_verify/profiles/__init__.py:88`

## Connected to

- **owns:** nothing
- **owned-by:** a cell of the [analysis](analysis.md)
- **joins:** [register entry](register-entry.md) (`target_id`), [source](source.md) (via `passages.find_passage`), [judge](../ai/judge.md)
- **looks-like-but-is-not:** a rule's `source` (NIST citation)

## If you change this

- **Hits:** `citation_*` (including `citation_scheme`), `cited_record_value`, `cross_reference`, `risk_entry_as_evidence`
  check types; `tests/property/test_citations.py`; golden files.
- **Does not hit:** Core checks, word limits.

## Surfaces

| Surface | Role |
|---|---|
| check types | read |

## See

- Source: [checks/context.py](../../../src/csf_verify/checks/context.py)
