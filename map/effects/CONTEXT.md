# Effects - what to open before a change

A catalog: find what you are changing, open the cards listed, and read each card's "If you
change this". This page copies no waterfall; if it and a card disagree, fix the card.

## Inside the repository

| If you are changing | Open first | Then |
|---|---|---|
| a rule's wording, severity or params | [rule](../objects/rules/rule.md) | [regenerate](../processes/regenerate.md) |
| which rules a use case runs, or a profile's layout or citation patterns | [profile](../objects/rules/profile.md) | [analysis](../objects/inputs/analysis.md), [citation](../objects/inputs/citation.md), [regenerate](../processes/regenerate.md) |
| a check type's logic or parameters | [check type](../objects/rules/check-type.md) | every rule using it (`grep -rn "check: <name>" profiles/`), [regenerate](../processes/regenerate.md) |
| citation parsing | [citation](../objects/inputs/citation.md) | [register entry](../objects/inputs/register-entry.md), [source](../objects/inputs/source.md) |
| a loader (workbook, document, sources, register, records) | the input's card in [inputs/](../objects/inputs/_index.md) | [check run](../processes/check-run.md), [browser run](../processes/browser-run.md) |
| `csf-verify.org.yaml` fields | [org config](../objects/rules/org-config.md) | [record](../objects/inputs/record.md), [example pack](../objects/examples/example-pack.md) |
| the CSF Core snapshot | [core snapshot](../objects/rules/core-snapshot.md) | [regenerate](../processes/regenerate.md) |
| the `Finding` or report models | [finding](../objects/outputs/finding.md), [findings report](../objects/outputs/findings-report.md) | every card in [outputs/](../objects/outputs/_index.md), [regenerate](../processes/regenerate.md) |
| `report.html` (template, CSS, script, charts) | [HTML report](../objects/outputs/html-report.md) | [regenerate](../processes/regenerate.md); browser tests |
| SARIF or Markdown output | [text reports](../objects/outputs/text-reports.md) | [regenerate](../processes/regenerate.md) |
| the annotated workbook | [annotated workbook](../objects/outputs/annotated-workbook.md) | [regenerate](../processes/regenerate.md) |
| the AI prompt, judge, adapters or cache | [judge](../objects/ai/judge.md) | [AI pass](../processes/ai-pass.md), [AI eval cases](../objects/ai/ai-eval-cases.md) |
| a dependency imported by checks, loaders or reports | [browser run](../processes/browser-run.md) | it must ship with Pyodide |
| the example pack | [example pack](../objects/examples/example-pack.md) | [golden files](../objects/examples/golden-files.md) |
| CLI options or exit status | [check run](../processes/check-run.md) | users' CI pipelines (below) |
| the version, sdist contents or workflows | [release](../processes/release.md) | |

## Outside the repository: what depends on it

Nothing inside the tree names these, so no card would show them breaking. Confirmed with the
maintainer on 2026-12-18:

| Consumer | Points at | Card |
|---|---|---|
| PyPI package `csf-verify` | the wheel: `src/csf_verify/`, `profiles/`, `schemas/`, `examples/device-lifecycle/` | [release](../processes/release.md) |
| csf-verify's own docs site on GitHub Pages, and `/app/` | `docs/` and the browser page build | [browser run](../processes/browser-run.md), [release](../processes/release.md) |
| SARIF readers | rule help links to `docs/rules/<profile>.md#<anchor>` on `main` | [text reports](../objects/outputs/text-reports.md) |
| Users' CI pipelines | `csf-verify check` options and exit status | [check run](../processes/check-run.md) |
| The project's real-model test kit (`real-ai-test/kit/run_sp1353_uc2.py`, outside the repo) | the CLI and its output files | [check run](../processes/check-run.md) |

## Outside the repository: what it depends on

A change upstream can break csf-verify without any change here.

| Upstream | Used as | Pinned in | Card |
|---|---|---|---|
| NIST CSF 2.0 Reference Tool (CPRT) JSON export | source of the Core snapshot | `reference/nist-csf-2.0/` (SHA256) | [core snapshot](../objects/rules/core-snapshot.md) |
| NIST SP 1353 IPD prompts, Organizational Profile template | source of every baseline rule and the table layout | `reference/nist-sp1353-ipd/` (SHA256) | [profile](../objects/rules/profile.md), [rule](../objects/rules/rule.md) |
| NIST SP 1353 Halverston example files | test and example input | `examples/nist-sp1353-halverston/` | [Halverston](../objects/examples/halverston.md) |
| Python 3.11 or later | runtime | `pyproject.toml` (`requires-python`), CI matrix 3.11 to 3.13 | [check run](../processes/check-run.md) |
| PyPI dependencies (pydantic, openpyxl, Jinja2, ...) | runtime and dev tools | `uv.lock`; list in `THIRD_PARTY.md` | [check run](../processes/check-run.md) |
| Pyodide on cdn.jsdelivr.net | Python in the browser page | `PYODIDE_VERSION`, `src/csf_verify/web/__init__.py:20` | [browser run](../processes/browser-run.md) |
| Model providers (Ollama, OpenAI-compatible, Anthropic) | the optional AI pass | adapter API versions in `src/csf_verify/ai/adapters/` | [AI pass](../processes/ai-pass.md) |

A new NIST release of SP 1353 or CSF goes in as a new reference folder and profile, never as an
edit (see [how-to-add](../_shared/how-to-add.md)).
