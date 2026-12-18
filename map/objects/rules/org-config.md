---
type: object
cluster: rules
universe: live
status: verified
verified: 2026-12-18
commit: 33731f9
entity: src/csf_verify/config.py
description: csf-verify.org.yaml - one organization's citation keys, risk register columns and record comparisons.
---

# Org config

`csf-verify.org.yaml` (Python: `OrgConfig`), passed with `--org-config`. Holds what is specific
to one organization, which never goes in a baseline profile.

## Why this shape

NIST's prompts name a fictional bank's citation keys and sources. Keeping those per organization
lets the baseline stay "NIST as written" and lets each user describe their own documents.

## Shape

- `organization`, `assessment_date`, `citations`, `risk_register`, `record_checks`:
  `src/csf_verify/config.py:66`
- A record check (claim pattern, record set, field, operator, value): `src/csf_verify/config.py:31`
- Risk register column names: `src/csf_verify/config.py:24`
- Schema: `schemas/org-config.schema.json`; examples: `examples/device-lifecycle/csf-verify.org.yaml`, `uc1/`, `uc3/`

## Connected to

- **owns:** citation pattern overrides, record checks
- **owned-by:** the user
- **joins:** [profile](profile.md) (citation overrides), [record](../inputs/record.md) (record checks)
- **looks-like-but-is-not:** a [profile](profile.md)

## If you change this

- **Hits:** `schemas/org-config.schema.json`, the example configs, `check_args` and the browser
  page's file pickers if a field is renamed, `docs/guide/inputs.md`.
- **Does not hit:** baseline profiles.

## Surfaces

| Surface | Role |
|---|---|
| users | write it |
| engine | reads it first: `src/csf_verify/engine.py:153` |

## See

- Source: [config.py](../../../src/csf_verify/config.py)
