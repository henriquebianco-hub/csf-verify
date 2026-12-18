---
type: object
cluster: inputs
universe: live
status: verified
verified: 2026-12-18
commit: 8d5c861
entity: src/csf_verify/loaders/selection.py
description: A community profile on NIST's draft Community Profile template (--community-profile), read as the outcomes it selects.
---

# Community profile

A CSF 2.0 Community Profile on NIST's draft template, or a CSV with its headers, passed with
`--community-profile` (Use Case 3). Python: a `Selection` of `SelectedOutcome`s; the check type
that reads it is `selection_covered`.

## Why this shape

A Target Profile often starts from a community profile, and leaving out one of its outcomes
should be a decision someone can see. The template lets a community put any value in Priority, so
which values mean "not selected", like the sheet and header names, are the rule's params in the
profile, not code. The comparison is csf-verify's own, so its findings are labeled extension.

## Shape

- `SelectedOutcome`, `Selection`, `SelectionLayout`, `read_selection`:
  `src/csf_verify/loaders/selection.py:18`, `:26`, `:38`, `:87`
- Passed through `RunInputs.community_profile` (`src/csf_verify/engine.py:59`) to
  `CheckContext.community_profile` (`src/csf_verify/checks/context.py:64`); recorded as input role
  `community-profile` (`src/csf_verify/engine.py:218`)
- The check reads it per rule: `src/csf_verify/checks/selection_covered.py:61`; missing input:
  `:116`
- The rule and the template's layout: `profiles/sp1353-ipd/uc3.yaml:422`
- Pinned template: `reference/nist-csf-2.0-community-profile/`

## Connected to

- **owns:** nothing
- **owned-by:** the user (filled in by a community, from NIST's template)
- **joins:** the [analysis](analysis.md) (column C), the [CSF Core](../rules/core-snapshot.md) (IDs outside it are named, not checked)
- **looks-like-but-is-not:** the [analysis](analysis.md) itself (NIST's Organizational Profile template); a [record](record.md)

## If you change this

- **Hits:** `selection_covered`, the `community-coverage` rule in both UC3 profiles, the CLI
  option, the browser page's file picker, the UC3 example's `community-profile.xlsx`, golden
  files.
- **Does not hit:** UC1 and UC2 profiles.

## Surfaces

| Surface | Role |
|---|---|
| users | supply a filled-in template or a CSV |
| browser page | "Community profile" file picker (Use Case 3) |

## See

- Source: [loaders/selection.py](../../../src/csf_verify/loaders/selection.py)
- Guide: [community profiles](../../../docs/guide/community-profiles.md)
