---
type: object
cluster: rules
universe: live
status: verified
verified: 2026-12-18
commit: 33731f9
entity: src/csf_verify/core/data/csf-2.0.json
description: The vendored CSF 2.0 Core (6 Functions, 22 Categories, 106 Subcategories, plus withdrawn CSF 1.1 IDs) and Privacy Framework 1.0 Core, built from NIST's CPRT exports.
---

# Core snapshot

The CSF 2.0 Core packaged with csf-verify (Python: `Core`), loaded once per process. "Layer" in
the Core sense (Function, Category, Subcategory) is not a finding's layer. Since v1.3 a second
catalog, the NIST Privacy Framework 1.0 Core (5 Functions, 18 Categories, 100 Subcategories), is
packaged the same way, for community profiles that select its outcomes (Genomic Data).

## Why this shape

Checks must run with no network, and the same Core must give the same findings everywhere. The
snapshot is built from a pinned NIST export with its SHA256, so every report can name it.

## Shape

- Loader and hash: `src/csf_verify/core/__init__.py:146`, cached `load_catalog`: `:179`,
  `load_core`: `:188`
- Outcome ID parsing: `src/csf_verify/core/__init__.py:23`, `:129`
- Another catalog's identifier shape (from its snapshot's `id_pattern`): `Core.claims`,
  `src/csf_verify/core/__init__.py:82`
- Built by `scripts/build_core.py` from `reference/nist-csf-2.0/csf-2.0-cprt-export.json`
  (SHA256 in `reference/nist-csf-2.0/README.md`); the Privacy Framework snapshot
  (`core/data/privacy-framework-1.0.json`) by `scripts/build_privacy_framework.py` from
  `reference/nist-privacy-framework-1.0/pf-1.0-cprt-export.json`

## Connected to

- **owns:** outcome IDs, texts, order, withdrawn IDs
- **owned-by:** NIST (source); csf-verify (snapshot)
- **joins:** `core_id_valid`, `core_text_matches`, `row_set`, `selection_covered` check types (other catalogs by the `catalog`, `catalogs` and `leave_to` params); finding sort order (`src/csf_verify/engine.py:87`); `CoreRef` in every report (`run.core`, and `run.catalogs` for the Privacy Framework)
- **looks-like-but-is-not:** the SP 1353 profile template in `reference/nist-sp1353-ipd/`

## If you change this

- **Hits:** every report's `run.core` hash (all golden files; the Privacy Framework snapshot:
  `run.catalogs`), finding order, Core checks, `tests/test_core_snapshot.py`.
- **Does not hit:** profiles, org config.

## Surfaces

| Surface | Role |
|---|---|
| engine, reports | read |

## See

- Source: [core/__init__.py](../../../src/csf_verify/core/__init__.py)
