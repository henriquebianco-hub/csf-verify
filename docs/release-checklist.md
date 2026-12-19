# Release checklist

What each planned release must ship, and the steps every release follows. The
[roadmap in the README](https://github.com/henriquebianco-hub/csf-verify/blob/main/README.md#roadmap)
is the summary; this page is the working list. Tick an item in the PR that ships it.

## Planned releases

### v1.2: Target Profiles against their community profile (1.2.0)

- [x] Read NIST's Community Profile template: which outcomes a community profile selects.
- [x] Check that a Use Case 3 Target Profile covers every outcome its community profile selects.
- [x] Rule docs, validation page and golden files regenerated; user guide
  ([community profiles](guide/community-profiles.md)) updated.
- [x] Known limitations planned for v1.2: [F3](guide/known-limitations.md#f3-absence-statements-and-the-citation-check)
  (mixed absence cells are warnings), [F5](guide/known-limitations.md#f5-note-a-is-read-differently-by-the-two-use-case-3-profiles)
  (one reading of note (a)) and [F8](guide/known-limitations.md#f8-prompt-requirements-with-no-check)
  (sentence count, Column Q separator, Low priority; policy sections stay with the reviewer).

### v1.3: NIST Privacy Framework outcomes (1.3.0)

- [x] Accept Privacy Framework outcomes (such as `ID.IM-P1`) for the Genomic Data community
  profile, so they are no longer Core ID errors.
- [x] Close [F14](guide/known-limitations.md#f14-outcomes-from-other-catalogs-are-errors) in the
  known limitations.

### v1.4: Easier reports for reviewers

- [ ] Findings grouped by CSF Function in the report.
- [ ] A printer-friendly report to file as PDF, stamped with the date and version.
- [ ] Report acceptance criteria in the [product spec](product-spec.md) still met; browser tests
  pass.

### v1.5: Informative references

- [ ] Each cited control (such as SP 800-53 AC-2) exists and maps to its outcome in NIST's
  published mappings.
- [ ] Close [F12](guide/known-limitations.md#f12-column-q-holds-citations-not-informative-references)
  in the known limitations.

### Later

- [ ] Official CSF 2.0 translations.
- [ ] More [measured results](measured-results.md): models, use cases, repeat runs.

## Every release

Steps that cannot be undone are marked **(irreversible)**.

1. [ ] Release PR: `uv run python scripts/bump_version.py X.Y.Z`. It sets the version (written
   only in `src/csf_verify/__init__.py`), dates the CHANGELOG section, updates `CITATION.cff` and
   the milestone row in the technical design, and regenerates the golden files and screenshots.
   Then update the README roadmap and this page by hand. CI fails if any of these still names
   the previous release (`tests/regressions/test_release_metadata.py`).
2. [ ] CI green on the release PR: Linux on Python 3.11 to 3.13, macOS, Windows, browser, docs,
   and the release job (wheel smoke test and the sdist's own tests).
3. [ ] Merge, then `gh release create vX.Y.Z --notes-file <notes>` from the CHANGELOG section.
   This publishes the documentation site and the browser page (`/app/`) from the tag; the
   **Docs site** run fails if the tag is not the package's version, or if the live page does not
   report the new version within 15 minutes.
4. [ ] Open the site and `/app/`; run the demo in the page.
5. [ ] **(irreversible)** Actions > Publish to PyPI > Run workflow with the tag. It checks the tag
   against the version, runs the tests, builds and uploads. A version number can never be reused.
6. [ ] `uv tool install csf-verify` on a clean machine; `csf-verify --version`.

The one-time setup (trusted publisher, the `pypi` environment) and the 1.0 steps (going public,
submitting to NIST) are recorded in `RELEASING.md` at the repository root.
