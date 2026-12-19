# How to walk the csf-verify map

Start at a cluster's `_index.md`, open the one card you need, and follow its **See** link to the
source. Never load a whole cluster. A card answers three things: what the noun is, why it has
this shape, and what a change to it hits first.

## Live, leftover, ghost

- **Live** (build and cite against these): the `csf-2.0`, `sp1353-ipd` and
  `sp1353-ipd-abbreviated` profiles for UC1-UC3, the `ai-advisory` profiles (only with `--ai`),
  the check types (32 since v1.2), all loaders, every report format, the browser page.
- **Leftover:** none found on 2026-12-17.
- **Ghost** (named, not shipped; do not build as if it existed): extension profiles. The engine
  merges any profile passed with `--profile` (`src/csf_verify/engine.py:154`) and labels its
  findings `layer: extension`, but no extension profile ships; the public-comment profile was
  dropped in v0.2. The one live use of `layer: extension` is a rule-level flag, on the
  `records-agree` rules (`profiles/sp1353-ipd/uc2.yaml:426`).

## Names that mean two things

| Word | Here it can mean | Card |
|---|---|---|
| profile | a rules YAML under `profiles/`, or a NIST CSF Organizational / Community Profile | [profile](objects/rules/profile.md) |
| register | the source register (UC2 part 1, or `register.csv`), or the organization's risk register | [register entry](objects/inputs/register-entry.md), [record](objects/inputs/record.md) |
| records | the system of record (`inventory.csv`), or the `records-agree` rules that compare against it | [record](objects/inputs/record.md) |
| check | a check type (Python in `checks/`), a rule (a profile entry using one), or the `check` command | [check type](objects/rules/check-type.md), [rule](objects/rules/rule.md) |
| source | an organization source document, or a rule's `source` (its NIST citation) | [source](objects/inputs/source.md), [rule](objects/rules/rule.md) |
| layer | a finding's layer (baseline, extension, ai-advisory), or a level of the CSF Core (Function, Category, Subcategory) | [finding](objects/outputs/finding.md), [core snapshot](objects/rules/core-snapshot.md) |
| UC1 / UC2 / UC3 | SP 1353's three use cases; also folder names under `examples/` and profile file names | [profile](objects/rules/profile.md) |
