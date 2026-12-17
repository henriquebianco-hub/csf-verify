---
type: object
cluster: inputs
universe: live
status: verified
verified: 2026-12-17
commit: f0d670d
entity: src/csf_verify/loaders/sources.py
description: One organization document passed with --sources, read to plain text for citation checks.
---

# Source

An organization document (policy, interview notes, risk register, ...) passed with `--sources`
(Python: `Source`). Not a rule's `source`, which is a NIST citation.

## Why this shape

Citation checks only need text and an ID, so every format becomes plain text once. Files that
can't be read become a notice in the report, not a crash.

## Shape

- `id`, `title`, `path`, `text`: `src/csf_verify/models.py:86`
- Readable kinds (md, txt, csv, xlsx, docx, pdf): `src/csf_verify/loaders/sources.py:11`; loader: `:82`; unread notices: `:34`
- Finding the cited passage: `src/csf_verify/passages.py:153`

## Connected to

- **owns:** its text
- **owned-by:** the user
- **joins:** [register entry](register-entry.md) (which document an ID is), [citation](citation.md), [judge](../ai/judge.md) (gets one passage)
- **looks-like-but-is-not:** a [rule](../rules/rule.md)'s source; a [record](record.md)

## If you change this

- **Hits:** `citation_in_sources`, `register_matches_sources`, `citation_support`; the
  browser page's bundled readers (`src/csf_verify/web/__init__.py:25`); privacy notes in `docs/PRIVACY.md`.
- **Does not hit:** the Core, layout checks.

## Surfaces

| Surface | Role |
|---|---|
| users | provide |
| AI layer | sends one passage at a time, never a whole document |

## See

- Source: [loaders/sources.py](../../../src/csf_verify/loaders/sources.py)
