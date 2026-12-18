---
type: object
cluster: rules
universe: live
status: verified
verified: 2026-12-18
commit: 33731f9
entity: src/csf_verify/profiles/__init__.py
description: One entry in a profile - a check type plus parameters, a severity and a cited NIST source.
---

# Rule

One entry in a profile's `rules:` list (Python: `RuleSpec`; after merging, `ResolvedRule`). A
rule uses a [check type](check-type.md); it is not one.

## Why this shape

"No source, no rule": every rule names the document, locator and a short quote it came from, so
a reviewer can check the check. The `<profile>.<usecase>.<slug>` ID is stable across versions and
feeds finding IDs and docs anchors.

## Shape

- `id`, `title`, `check`, `params`, `severity`, `source`, `notes`, optional `layer`:
  `src/csf_verify/profiles/__init__.py:36`
- ID format enforced: `src/csf_verify/profiles/__init__.py:50`
- `layer` on the rule overrides its profile's (used by `records-agree`, `layer: extension`):
  `src/csf_verify/profiles/__init__.py:228`, `profiles/sp1353-ipd/uc2.yaml:426`
- Resolved source: rule locator and quote plus the profile's document and URL:
  `src/csf_verify/profiles/__init__.py:221`

## Connected to

- **owns:** its `params` (validated against the check type's `P` model)
- **owned-by:** [profile](profile.md)
- **joins:** [finding](../outputs/finding.md) (`rule_id`, `rule_source`), `RuleInfo` in the [findings report](../outputs/findings-report.md)
- **looks-like-but-is-not:** a [check type](check-type.md); an organization [source](../inputs/source.md)

## If you change this

- **Hits:** finding IDs for that rule (the ID is hashed into them), golden files, rule docs,
  `docs/validation.md`, SARIF rule entries.
- **Does not hit:** other rules' findings, the engine.

## Surfaces

| Surface | Role |
|---|---|
| every report | shows title, severity, layer and source per finding |

## See

- Source: [profiles/__init__.py](../../../src/csf_verify/profiles/__init__.py)
