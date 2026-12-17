---
type: object
cluster: outputs
universe: live
status: verified
verified: 2026-12-17
commit: 497361d
entity: src/csf_verify/report/html/__init__.py
description: report.html - one offline, self-contained file for the reviewer, readable with JavaScript off.
---

# HTML report

`report.html`: the reviewer's main view, with all CSS, script, SVG charts and data inlined.

## Why this shape

Reviewers open it from email or a share, often offline, and it holds untrusted analysis text.
A strict Content Security Policy with a hashed script, autoescaping and `textContent` only keep
it safe; acceptance criteria R1-R15 live in `docs/product-spec.md`.

## Shape

- Render: `src/csf_verify/report/html/__init__.py:69`; view model: `src/csf_verify/report/view.py:272`
- Assets: `report.html.j2`, `report.css`, `report.js`, `charts.py` (SVG in Python) in
  `src/csf_verify/report/html/`
- CSP: `src/csf_verify/report/html/report.html.j2:7`; script hash: `src/csf_verify/report/html/__init__.py:64`

## Connected to

- **owns:** charts, view labels (`src/csf_verify/report/view.py:19`)
- **owned-by:** [findings report](findings-report.md) (pure function of it plus the Core)
- **joins:** the browser page, which renders it with the same code
- **looks-like-but-is-not:** the browser page (`src/csf_verify/web/`), which is an app, not a report

## If you change this

- **Hits:** golden `report.html` files, `tests/report/` including the browser and accessibility
  tests (run with `-m browser`), product-spec criteria R1-R15.
- **Does not hit:** `findings.json`, SARIF, Markdown.

## Surfaces

| Surface | Role |
|---|---|
| reviewers | read, filter, sort, print |

## See

- Source: [report/html/__init__.py](../../../src/csf_verify/report/html/__init__.py)
