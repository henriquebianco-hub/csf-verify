---
type: object
cluster: rules
universe: live
status: verified
verified: 2026-12-18
commit: 33731f9
entity: src/csf_verify/core/data/csf-2.0.json
description: The vendored CSF 2.0 Core (6 Functions, 22 Categories, 106 Subcategories, plus withdrawn CSF 1.1 IDs), built from NIST's CPRT export.
---

# Core snapshot

The CSF 2.0 Core packaged with csf-verify (Python: `Core`), loaded once per process. "Layer" in
the Core sense (Function, Category, Subcategory) is not a finding's layer.

## Why this shape

Checks must run with no network, and the same Core must give the same findings everywhere. The
snapshot is built from a pinned NIST export with its SHA256, so every report can name it.

## Shape

- Loader and hash: `src/csf_verify/core/__init__.py:127`, cached `load_core`: `:153`
- Outcome ID parsing: `src/csf_verify/core/__init__.py:18`, `:110`
- Built by `scripts/build_core.py` from `reference/nist-csf-2.0/csf-2.0-cprt-export.json`
  (SHA256 in `reference/nist-csf-2.0/README.md`)

## Connected to

- **owns:** outcome IDs, texts, order, withdrawn IDs
- **owned-by:** NIST (source); csf-verify (snapshot)
- **joins:** `core_id_valid`, `core_text_matches`, `row_set` check types; finding sort order (`src/csf_verify/engine.py:84`); `CoreRef` in every report
- **looks-like-but-is-not:** the SP 1353 profile template in `reference/nist-sp1353-ipd/`

## If you change this

- **Hits:** every report's `run.core` hash (all golden files), finding order, Core checks,
  `tests/test_core_snapshot.py`.
- **Does not hit:** profiles, org config.

## Surfaces

| Surface | Role |
|---|---|
| engine, reports | read |

## See

- Source: [core/__init__.py](../../../src/csf_verify/core/__init__.py)
