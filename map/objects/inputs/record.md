---
type: object
cluster: inputs
universe: live
status: verified
verified: 2026-12-17
commit: f0d670d
entity: src/csf_verify/loaders/records.py
description: A system-of-record row (inventory, requirements, risk register) that claims are compared against.
---

# Record

A row from a system of record such as `inventory.csv` or UC3's `requirements.csv` (`--records`),
or from the risk register (`--risk-register`). Python: `Record`, keyed by file stem as its set.

## Why this shape

An analysis can cite correctly and still be wrong about the organization. Declared comparisons
in the [org config](../rules/org-config.md) check claims against the records. That method is
csf-verify's own, so those findings are labeled extension.

## Shape

- `set`, `fields`, `row`: `src/csf_verify/models.py:93`; loader: `src/csf_verify/loaders/records.py:33`
- Records keyed by file stem; risk register loaded with its ID and status columns:
  `src/csf_verify/engine.py:162`
- Comparisons: `RecordCheck`, `src/csf_verify/config.py:31`

## Connected to

- **owns:** nothing
- **owned-by:** the user
- **joins:** [org config](../rules/org-config.md), `record_consistency`, `cited_record_value`, `risk_entry_as_evidence`
- **looks-like-but-is-not:** a [register entry](register-entry.md); a [source](source.md)

## If you change this

- **Hits:** the three check types above, record checks in example org configs, golden files.
- **Does not hit:** NIST baseline rules other than `records-agree` and the risk register rules.

## Surfaces

| Surface | Role |
|---|---|
| users | export from their own systems |

## See

- Source: [loaders/records.py](../../../src/csf_verify/loaders/records.py)
