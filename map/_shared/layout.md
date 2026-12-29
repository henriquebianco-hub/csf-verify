# Layout - where each part of the code lives

One line per folder. For what each part means and what a change hits, see the object cards in [../objects/](../objects/CONTEXT.md).

```
src/csf_verify/
  cli.py            Typer CLI (the only module that imports Typer)
  examples.py       built-in example inputs (demo, tests, browser page)
  outputs.py        render a report into its output files as bytes (CLI and browser)
  browser.py        entry point the browser page calls under Pyodide
  fuzzy.py          pure-Python similarity scores (same as RapidFuzz's ratio/token_set_ratio)
  web/              browser page: static/ (index.html, app.js, worker.js, app.css), build_site,
                    bundle zip, server.py for `csf-verify ui` (127.0.0.1 only)
  models.py         Pydantic models: Analysis, Row, Citation, Source, Record, Finding
  core/             Core loader + vendored CPRT JSON snapshots (CSF 2.0, Privacy Framework 1.0)
  loaders/          xlsx/csv tables, UC1 reports (document.py: docx/md into sections and Category
                    rows), sources (md/txt/csv/xlsx/docx/pdf), source register, system of record
  checks/           one module per check type; registered by name in checks/registry.py
  profiles/         profile loading, schema validation, extends/override merge
  ai/               Judge protocol, adapters/ (openai_compat, anthropic), cache, prompts/
  report/           json, sarif, markdown, html, xlsx_annotate
    html/           report.html.j2, report.css, report.js, charts.py (SVG); inlined at render
profiles/           csf-2.0/, privacy-framework-1.0/, sp1353-ipd/, sp1353-ipd-abbreviated/
reference/          pinned NIST source files (prompts, templates, CSF 2.0 and PF 1.0 exports), SHA256
schemas/            profile.schema.json, findings.schema.json
examples/device-lifecycle/   synthetic org, sources, register, inventory, AI analysis, expected/
  uc1/                       UC1 report (.docx), org config (citation keys), expected/
  uc3/                       UC3 analysis, requirements, org config (citation keys), expected/
  clean/                     every example with its mistakes corrected (zero findings)
reproducibility/    saved real AI answers (runs/), scripts to repeat and re-check them, recorded
                    findings per version (results/), the prompt for an independent check
tests/              unit tests per check type, profile tests, golden tests on examples
docs/               docs site (Zensical, zensical.toml); docs/rules/ and docs/validation.md are
                    generated, do not hand-edit. Links to files outside docs/ use GitHub URLs
```
