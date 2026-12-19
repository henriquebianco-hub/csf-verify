---
type: process
status: verified
verified: 2026-12-19
commit: 33731f9
description: Release a version - version bump PR, GitHub release (deploys the docs site and page), then PyPI by hand.
consumes: [../objects/examples/golden-files.md]
produces: []
---

# Release

Version bump and changelog in a PR, then a GitHub release, which deploys the docs site with the
browser page, then a hand-started PyPI publish. Some steps cannot be undone.

## Input → Movement → Output

A release PR runs `scripts/bump_version.py X.Y.Z`: it sets the version, which is written only in
`src/csf_verify/__init__.py` (`pyproject.toml` reads it), dates the changelog, updates
`CITATION.cff` and the technical design's milestone row, and regenerates the golden files and
screenshots; the PR also ticks what shipped in the release checklist and the README roadmap.
`tests/regressions/test_release_metadata.py` fails while any of these names another release.
Publishing the GitHub release triggers the Pages workflow, which builds the site from the tag,
refuses a tag that doesn't match the version, and after deploying checks that the live page
reports it. Run by hand, it rebuilds the latest release, never main. The PyPI workflow is
started by hand with the tag and refuses a tag that doesn't match the version.

## Why this shape

A PyPI version can never be uploaded twice and the docs site is public, so each irreversible step
is a separate, deliberate action after green CI.

## Steps

1. Checklist: `docs/release-checklist.md`, "Every release" (planned scope per version is there too);
   one-time setup and the 1.0 steps stay in `RELEASING.md`.
2. CI on the release PR, including the sdist's own test suite: `.github/workflows/ci.yml:63`
3. GitHub release triggers the docs site and `/app/` build from the tag: `.github/workflows/pages.yml:13`; tag checked against the version: `:54`; live page checked after deploy: `:83`
4. PyPI publish by hand, tag checked against the version: `.github/workflows/publish.yml:9`, `:29`

## If you change this

- **Hits:** `docs/release-checklist.md` and the README roadmap (tick what shipped),
  `scripts/bump_version.py` and `tests/regressions/test_release_metadata.py` (every file that
  names the release, the screenshot stamp `docs/images/screenshots.json`, sdist contents), the
  Pages site, PyPI users.
- **Does not hit:** reports or rules.

## Surfaces

| Surface | Role |
|---|---|
| the maintainer | approves the `pypi` environment, starts the publish |
| PyPI, GitHub Pages | receive the release |

## See

- Source: [publish.yml](../../.github/workflows/publish.yml)
