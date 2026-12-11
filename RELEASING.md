# Releasing csf-verify 1.0

This checklist covers making the repository public, the first PyPI release, the documentation
site and the submission to NIST. Steps marked **(irreversible)** cannot be undone, so the
maintainer does each one deliberately, in this order.

## 1. Before going public (reversible)

- [x] **Commit history privacy.** 22 early commits carry the maintainer's personal email address
  as author. Decided 2026-12-11: keep the history as it is.
- [ ] **History scan.** The full history was searched for API keys, tokens, private keys and email
  addresses (2026-12-11). Nothing was found apart from the address above. Repeat the scan just
  before going public if there are new commits.
- [ ] **Text that says "until v1.0".** Update it in the v1.0 release PR:
  - `README.md`: status line, remove "Not yet on PyPI", add `uv tool install csf-verify` /
    `pipx install csf-verify` to the quick start.
  - `docs/guide/install.md`: install from PyPI first; drop "Access to the repository".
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

## 4. Publish to PyPI (irreversible)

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

- [ ] The repository, PyPI package and documentation site are live.
- [ ] Send the email below from the maintainer's own address.

Draft:

> **Subject:** CSF 2.0 community resource submission: csf-verify, an open-source checker for
> AI-generated CSF 2.0 analyses (SP 1353)
>
> Dear CSF team,
>
> I would like to submit csf-verify for the Community-Submitted CSF 2.0 Resources page, under
> Tools.
>
> csf-verify is a free, open-source (Apache-2.0) tool that helps the "qualified personnel" whom
> the initial public draft of SP 1353 asks to review AI output. It checks an AI-generated CSF 2.0
> analysis, made with any AI tool following SP 1353's three use cases (Governance Review, Current
> State Profile, Target State Profile). Its checks are derived from SP 1353's three use cases and
> the CSF 2.0 Core, and compare the analysis with:
>
> - what SP 1353's prompt for that use case asks for (required rows and columns, citation and
>   status formats, observed versus documented evidence),
> - the official CSF 2.0 Core, loaded from the CSF 2.0 Reference Tool export (identifiers and
>   outcome text; a CSF 1.1 identifier is reported with where NIST moved it), and
> - the organization's own sources and records (citations that resolve, claims that agree with an
>   inventory or risk register).
>
> It was built for SP 1353, but it also works for Target Profiles that start from a CSF 2.0
> Community Profile. We reviewed all 16 listed on your CSF 2.0 Profiles page, checking every CSF
> identifier in each available profile file against the Core: the 9 that use only CSF 2.0 Core
> outcomes work as they are, and the roadmap covers the rest. Next is a check that a
> Target Profile includes every outcome its community profile selects; after that, the Privacy
> Framework outcomes in the Genomic Data profile, and the CSA and CRI catalogs if their terms
> allow. The review is published here:
> https://henriquebianco-hub.github.io/csf-verify/guide/community-profiles/
>
> While running that review, we noticed something we would like to pass on, in case it is useful
> before the final version: in the initial public draft of NIST IR 8323 Rev. 2 (PNT Profile), the
> quick-reference pages of the appendix (PDF pages 120 to 123) cite six identifiers that CSF 2.0
> withdrew (ID.AM-06, PR.AC-01, PR.AC-04, PR.DS-05, PR.IP-09, PR.PT-04) and one, "RS.RA", that is
> not in the Core. The profile's main tables use CSF 2.0 identifiers throughout. The CSF 2.0
> Reference Tool records where each withdrawn outcome went (for example, PR.AC-01 was incorporated
> into PR.AA-01 and PR.AA-05), which may make the update quick. We would be glad to share the
> full list or rerun the check on later drafts.
>
> Each finding names the rule, quotes the NIST text it comes from, and points to the exact cell or
> paragraph. Reports are HTML, Markdown, JSON, SARIF and an annotated copy of the spreadsheet. It
> runs locally from the command line or in a browser page, and the organization's documents are
> never uploaded. Optional AI-assisted checks can test whether cited passages support each claim,
> with a local model or the user's own provider. They are off by default and always labelled
> advisory.
>
> Every rule is documented with its source text, passing and failing examples, and the tests that
> cover it: https://henriquebianco-hub.github.io/csf-verify/validation/
>
> - Repository: https://github.com/henriquebianco-hub/csf-verify
> - Documentation: https://henriquebianco-hub.github.io/csf-verify/
> - PyPI: https://pypi.org/project/csf-verify/
>
> The tool is independent and not affiliated with or endorsed by NIST. It follows the initial
> public draft of SP 1353 and will be updated when NIST publishes the final version.
>
> Kind regards,
> Henrique Bernardino Bianco
