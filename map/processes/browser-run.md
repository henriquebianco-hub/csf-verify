---
type: process
status: verified
verified: 2026-12-18
commit: 33731f9
description: The browser page - the same engine under Pyodide in a Web Worker; files never leave the tab.
consumes: [../objects/inputs/analysis.md, ../objects/inputs/source.md, ../objects/examples/example-pack.md]
produces: [../objects/outputs/findings-report.md, ../objects/outputs/html-report.md, ../objects/outputs/text-reports.md, ../objects/outputs/annotated-workbook.md]
---

# Browser run

The static page served by `csf-verify ui` (127.0.0.1 only) and on GitHub Pages at `/app/`.

## Input → Movement → Output

The page hands picked files to a Web Worker. The worker loads Pyodide, unpacks the csf-verify
bundle and calls `csf_verify.browser.check`, which runs the same engine and renderers. The page
offers the outputs as downloads.

## Why this shape

No hosted service: the user's files stay in the tab. That is why the engine must stay pure
Python (or ship with Pyodide) and why loaders accept bytes.

## Steps

1. Build the page and bundle (package, profiles, examples, pure-Python deps):
   `src/csf_verify/web/__init__.py:101`, `:60`; local server: `src/csf_verify/web/server.py:63`
2. Worker loads Pyodide packages and unpacks the bundle: `src/csf_verify/web/static/worker.js:15`
3. Request JSON to `RunInputs`: `src/csf_verify/browser.py:41`
4. Run, render every format, return a summary and a redacted bug report: `src/csf_verify/browser.py:87`

## If you change this

- **Hits:** `tests/web/` (browser tests fetch Pyodide), `PYODIDE_VERSION` and `PYODIDE_PACKAGES`,
  the worker's CSP (`src/csf_verify/web/__init__.py:90`), `docs/guide/web.md`, `docs/PRIVACY.md`,
  the Pages deploy (see [release](release.md)).
- **Does not hit:** the CLI. Any new dependency imported by checks or reports must ship with
  Pyodide or the page breaks (a test enforces this).

## Surfaces

| Surface | Role |
|---|---|
| users without Python | run checks in the browser |
| `cdn.jsdelivr.net` | serves Pyodide to the worker only (or `--pyodide-dir`) |

## See

- Objects: [example pack](../objects/examples/example-pack.md), [findings report](../objects/outputs/findings-report.md)
- Source: [browser.py](../../src/csf_verify/browser.py)
