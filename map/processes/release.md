---
type: process
status: verified
verified: 2026-12-18
commit: 33731f9
description: Release a version - version bump PR, GitHub release (deploys the docs site and page), then PyPI by hand.
consumes: [../objects/examples/golden-files.md]
produces: []
---

# Release

Version bump and changelog in a PR, then a GitHub release, which deploys the docs site with the
browser page, then a hand-started PyPI publish. Some steps cannot be undone.

## Input → Movement → Output

A release PR sets `pyproject.toml` and `src/csf_verify/__init__.py` to the new version and dates
the changelog. Publishing the GitHub release triggers the Pages workflow. The PyPI workflow is
started by hand with the tag and refuses a tag that doesn't match the version.

## Why this shape

A PyPI version can never be uploaded twice and the docs site is public, so each irreversible step
is a separate, deliberate action after green CI.

## Steps

1. Checklist: `RELEASING.md` (written for 1.0; its PyPI and NIST steps are marked irreversible).
2. CI on the release PR, including the sdist's own test suite: `.github/workflows/ci.yml:63`
3. GitHub release triggers the docs site and `/app/` build: `.github/workflows/pages.yml:10`
4. PyPI publish by hand, tag checked against the version: `.github/workflows/publish.yml:9`, `:29`

## If you change this

- **Hits:** `tests/regressions/test_release_metadata.py` (version and sdist contents), the Pages
  site, PyPI users.
- **Does not hit:** reports or rules.

Note: `publish.yml`'s header comment points to `docs/release-checklist.md`, which does not exist;
the checklist is `RELEASING.md`.

## Surfaces

| Surface | Role |
|---|---|
| the maintainer | approves the `pypi` environment, starts the publish |
| PyPI, GitHub Pages | receive the release |

## See

- Source: [publish.yml](../../.github/workflows/publish.yml)
