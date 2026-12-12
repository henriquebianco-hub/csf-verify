# Releasing csf-verify 1.0

This checklist covers making the repository public, the first PyPI release, the documentation
site and the submission to NIST. Steps marked **(irreversible)** cannot be undone, so the
maintainer does each one deliberately, in this order.

## 1. Before going public (reversible)

- [x] **Commit history privacy.** The maintainer's personal email address is the author of the
  initial commit and of every pull request merge commit (31 commits on 2026-12-11). Decided
  2026-12-11: keep the history as it is.
- [ ] **History scan.** The full history was searched for API keys, tokens, private keys and email
  addresses (2026-12-11, twice). Nothing was found apart from the address above. Repeat the scan
  just before going public if there are new commits.
- [ ] **Text that says "until v1.0".** Update it in the v1.0 release PR:
  - `README.md`: status line. Only if publishing to PyPI: remove "Not yet on PyPI", add
    `uv tool install csf-verify` / `pipx install csf-verify` to the quick start.
  - `docs/guide/install.md`: drop "Access to the repository"; only if publishing to PyPI, install
    from PyPI first.
  - `docs/guide/web.md`, `docs/guide/faq.md`: the hosted page at
    `https://henriquebianco-hub.github.io/csf-verify/app/`.
  - `docs/PRIVACY.md`: the documentation site and hosted page rows become "Available".
  - `docs/product-spec.md`, `docs/technical-design.md`, `CLAUDE.md`, `zensical.toml`: drop
    "private until v1.0".
  - `pyproject.toml`: version `1.0.0`; classifier `Development Status :: 5 - Production/Stable`.
  - `CHANGELOG.md`: `## [1.0.0]`.
- [ ] The release PR's CI is green (Linux on Python 3.11 to 3.13, macOS, Windows, browser, docs).
- [ ] `uv build` and `uvx twine check --strict dist/*`; install the wheel in a clean environment
  and run `csf-verify demo`.

## 2. Make the repository public (irreversible)

Settings > General > Danger Zone > Change visibility > Public. Forks and clones made while it is
public cannot be recalled. Then:

- [ ] Settings > Code security: turn on **Private vulnerability reporting** (`docs/SECURITY.md`
  points to it), Dependabot alerts and secret scanning.
- [ ] Settings > Branches: protect `main` (pull requests and passing CI required).
- [ ] Settings > Pages > Source: **GitHub Actions**.

## 3. Release on GitHub, then the documentation site

- [ ] Merge the release PR, then `gh release create v1.0.0 --notes-file <notes>` from the
  CHANGELOG section. Publishing the release starts the **Docs site** workflow, which publishes
  the site and the browser page (`/app/`). It is skipped while the repository is private.
- [ ] Open `https://henriquebianco-hub.github.io/csf-verify/` and `/app/`; run the demo in the
  page.

## 4. Publish to PyPI (irreversible; done 2026-12-11 for 1.0.0)

A version number, once uploaded, can never be reused, even after deletion.

- [ ] One-time setup, done by the maintainer: on pypi.org, sign in (turn on two-factor
  authentication) and add a **pending trusted publisher** for project `csf-verify`: owner
  `henriquebianco-hub`, repository `csf-verify`, workflow `publish.yml`, environment `pypi`. No API
  token is created or stored.
- [ ] In GitHub, Settings > Environments > `pypi`: require the maintainer's approval.
- [ ] Actions > **Publish to PyPI** > Run workflow, tag `v1.0.0`. It checks that the tag matches the
  version, runs the tests, builds, and uploads.
- [ ] `uv tool install csf-verify` on a clean machine; `csf-verify --version`.

## 5. Submit to NIST (irreversible: an email sent)

NIST lists community resources on
[Community-Submitted CSF 2.0 Resources](https://www.nist.gov/cyberframework/csf-20-resources-0).
NIST's criteria for inclusion are: publicly available on the Internet, accurate, comprehensive
for a given dimension of the Framework, free of charge, and not an advertisement for a product or
service. Submissions go to csf@nist.gov with a brief description and a link, and NIST staff review
them. Its Tools section already lists open-source GitHub tools.

- [ ] The repository and documentation site are live (and the PyPI package, if published), and
  every link in the email works.
- [ ] Send the email below from the maintainer's own address.

Draft (agreed 2026-12-11; send about a week after the repository is public, once every link
works):

> **To:** csf@nist.gov
>
> **Subject:** Resource submission (Tools): csf-verify, a free checker for AI-generated CSF 2.0 analyses
>
> Dear CSF team,
>
> I would like to submit csf-verify for the Tools section of the Community-Submitted CSF 2.0
> Resources page.
>
> **What it is.** SP 1353 (initial public draft) says AI-generated CSF analyses should always be
> reviewed by qualified personnel. csf-verify is a free, open-source (Apache-2.0) tool for that
> reviewer. It checks an analysis made with any AI tool against:
>
> - what the SP 1353 prompt for its use case asks for (rows, columns, statuses, citation formats),
> - the CSF 2.0 Core, loaded from the CSF 2.0 Reference Tool export (an outdated CSF 1.1
>   identifier is reported with where NIST moved it), and
> - the organization's own documents and records (citations that exist, claims that agree with an
>   inventory or risk register).
>
> Each finding points to the exact cell or paragraph and quotes the NIST text the check is derived
> from. The checks are deterministic and run on the user's computer, from the command line or a
> browser page they run locally, and never upload documents. Optional AI-assisted checks are off by
> default and labelled advisory.
>
> **How it meets your criteria.**
>
> - Publicly available and free: source and documentation at the links below.
> - Accurate: every check is listed with its NIST source, passing and failing examples, and the
>   tests that cover it (https://henriquebianco-hub.github.io/csf-verify/validation/).
> - Comprehensive for one dimension of the Framework: all three SP 1353 use cases and the full
>   CSF 2.0 Core. It also works with 9 of the 16 CSF 2.0 Community Profiles as they are, which I
>   verified against each profile's own file
>   (https://henriquebianco-hub.github.io/csf-verify/guide/community-profiles/).
> - Not an advertisement: there is no paid version, account or tracking.
>
> **Something I noticed, shared in case it helps.** While checking the community profiles, I saw
> that the quick-reference pages in the appendix of the IR 8323 Rev. 2 initial public draft (PNT
> Profile, PDF pages 120 to 123) cite six identifiers that CSF 2.0 withdrew (ID.AM-06, PR.AC-01,
> PR.AC-04, PR.DS-05, PR.IP-09, PR.PT-04) and "RS.RA", which is not a CSF identifier. The main
> profile tables use CSF 2.0 identifiers throughout, and the Reference Tool records where each
> withdrawn outcome went. I would be glad to send the full list or rerun the check on later drafts.
>
> - Repository: https://github.com/henriquebianco-hub/csf-verify
> - Documentation: https://henriquebianco-hub.github.io/csf-verify/
>
> csf-verify is an independent project, not affiliated with or endorsed by NIST. It follows the
> SP 1353 initial public draft and will be updated when the final version is published.
>
> Thank you for considering it.
>
> Kind regards,
> Henrique Bernardino Bianco
> https://www.linkedin.com/in/henriquebianco/
