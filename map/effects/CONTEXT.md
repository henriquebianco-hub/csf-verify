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

## From outside the repository

Nothing inside the tree names these, so no card would show them breaking. Known on 2026-12-18:

| Consumer | Points at | Card |
|---|---|---|
| PyPI package `csf-verify` | the wheel: `src/csf_verify/`, `profiles/`, `schemas/`, `examples/device-lifecycle/` | [release](../processes/release.md) |
| GitHub Pages site and `/app/` | `docs/` and the browser page build | [browser run](../processes/browser-run.md), [release](../processes/release.md) |
| SARIF readers | rule help links to `docs/rules/<profile>.md#<anchor>` on `main` | [text reports](../objects/outputs/text-reports.md) |
| Users' CI pipelines | `csf-verify check` options and exit status | [check run](../processes/check-run.md) |
| The project's real-model test kit (`real-ai-test/kit/run_sp1353_uc2.py`, outside the repo) | the CLI and its output files | [check run](../processes/check-run.md) |

Ask the maintainer before assuming this list is complete.
