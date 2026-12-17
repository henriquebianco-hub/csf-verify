---
type: object
cluster: rules
universe: live
status: verified
verified: 2026-12-17
commit: f0d670d
entity: src/csf_verify/profiles/__init__.py
description: A YAML file of rules under profiles/; the run merges csf-2.0, one use-case profile and any extras.
---

# Profile

A rules file under `profiles/` (Python: `Profile`). Not a NIST CSF Organizational or Community
Profile, which is what the analysis being checked is.

## Why this shape

Everything that comes from a NIST document lives here, so the engine stays generic and each rule
can be traced to the prompt it came from. One baseline profile per use case and prompt variant
means a new NIST draft is a new folder, not an edit.

## Shape

- Fields: `id`, `version`, `title`, `layer`, `use_case`, `prompt_variant`, `extends`,
  `source`, `layout`, `citations`, `rules`, `disable`: `src/csf_verify/profiles/__init__.py:109`
- Run order: `csf-2.0`, then `baseline_profile_id(use_case, variant)`, then `--profile` extras,
  then `ai-advisory.<uc>` with `--ai`: `src/csf_verify/engine.py:133`
- Merge: later profiles add, replace (same rule ID) or `disable` rules; exactly one must define
  the table layout: `src/csf_verify/profiles/__init__.py:192`
- Organization citation patterns override the profile's: `src/csf_verify/profiles/__init__.py:229`
- Folders: `profiles/csf-2.0/`, `profiles/sp1353-ipd/`, `profiles/sp1353-ipd-abbreviated/`,
  `profiles/ai-advisory/`; each profile carries its own version, recorded in every report.

## Connected to

- **owns:** [rule](rule.md), the table layout (`LayoutSpec`, `src/csf_verify/profiles/__init__.py:69`), citation patterns
- **owned-by:** none; selected by use case and prompt variant
- **joins:** [org config](org-config.md) (citation overrides), [analysis](../inputs/analysis.md) (layout tells the loader where columns are)
- **looks-like-but-is-not:** a NIST CSF Organizational Profile (the input); [org config](org-config.md) (per-organization, not per-use-case)

## If you change this

- **Hits:** `docs/rules/` and `docs/validation.md` (regenerate), golden `expected/` files, the
  profile's `version`, `schemas/profile.schema.json` if a field changes, `tests/test_profiles.py`
  (quotes must appear verbatim in `reference/nist-sp1353-ipd/`).
- **Does not hit:** check type code in `src/csf_verify/checks/`, unless a new parameter is needed.

## Surfaces

| Surface | Role |
|---|---|
| engine, CLI, browser page | read |
| `scripts/gen_rule_docs.py` | reads, writes `docs/rules/` |
| reviewers | read the rule docs and each finding's source |

## See

- Source: [profiles/__init__.py](../../../src/csf_verify/profiles/__init__.py)
