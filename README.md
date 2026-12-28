# csf-verify

**Made a NIST CSF 2.0 analysis with AI, using one of NIST SP 1353's three use-case prompts? Verify
it with csf-verify before you rely on it.**

[![PyPI](https://img.shields.io/pypi/v/csf-verify)](https://pypi.org/project/csf-verify/)
[![Python](https://img.shields.io/pypi/pyversions/csf-verify)](https://pypi.org/project/csf-verify/)
[![CI](https://github.com/henriquebianco-hub/csf-verify/actions/workflows/ci.yml/badge.svg)](https://github.com/henriquebianco-hub/csf-verify/actions/workflows/ci.yml)
[![License: Apache-2.0](https://img.shields.io/badge/license-Apache--2.0-blue)](https://github.com/henriquebianco-hub/csf-verify/blob/main/LICENSE)
[![Try it in your browser](https://img.shields.io/badge/try_it-in_your_browser-0b4f8a)](https://henriquebianco-hub.github.io/csf-verify/app/)

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/henriquebianco-hub/csf-verify/main/docs/images/report-dark.png">
  <img alt="The csf-verify report on the example analysis: a result line saying 17 errors to resolve, summary tiles, and findings by CSF Function" src="https://raw.githubusercontent.com/henriquebianco-hub/csf-verify/main/docs/images/report-light.png" width="800">
</picture>

| 1. Any AI writes the analysis | 2. csf-verify checks it | 3. A person reviews the findings |
| --- | --- | --- |
| ChatGPT, Copilot, Claude, Gemini, a local model or a GRC tool, following one of NIST SP 1353's three use cases | Against the SP 1353 prompt, the official CSF 2.0 Core and your own records. No AI needed, same result every time | One report: every finding, the check behind it and the NIST text that check comes from |

## Contents

- [Why it exists](#why-it-exists)
- [How it works](#how-it-works)
- [AI is optional](#ai-is-optional)
- [Measured results](#measured-results)
- [Quick start](#quick-start)
- [Features](#features)
- [Data sources](#data-sources)
- [Limitations](#limitations)
- [Roadmap](#roadmap)
- [Citing csf-verify](#citing-csf-verify)
- [Privacy, security and contributing](#privacy-security-and-contributing)

## Why it exists

Organizations increasingly use AI to map their policies and evidence to the NIST Cybersecurity
Framework 2.0. NIST's draft [SP 1353](https://csrc.nist.gov/pubs/sp/1353/ipd) shows how, with three
use cases and example prompts:

1. **Governance Review**: check the governance documents for consistency (a written report).
2. **Current State Profile**: rate all 106 CSF Subcategories from the organization's evidence.
3. **Target State Profile**: set target outcomes and priorities.

SP 1353 also says that AI-generated content "should always be reviewed by qualified personnel."
That review is hard to do by hand: a Current State Profile has 106 rated rows, each with
citations, and a model can invent a citation, use an outdated CSF 1.1 identifier, skip rows, or
claim a control the risk register shows is still open.

csf-verify is for that reviewer. It does not write the analysis and does not replace the
reviewer's judgment. It checks what can be checked, so the reviewer can spend their time on what
can't. It never says an organization is "compliant".

**It works with any AI, for the three SP 1353 use cases.** Most organizations already use an assistant or a vendor tool and will
not change it to get a check. csf-verify reads the result: an XLSX or CSV on NIST's Organizational
Profile template (Use Cases 2 and 3) or a Word or Markdown report (Use Case 1). An analysis made by
a generator tool can be checked once it is in one of those formats.

## How it works

csf-verify runs three layers of checks and lists every finding with its source:

| Layer | What it checks | Examples |
| --- | --- | --- |
| **The SP 1353 prompt** | What the prompt for the use case asks for | All 106 rows present and in order; a rating on every row; every claim cited; word limits; no remediation advice in a current-state analysis |
| **The CSF 2.0 Core** | NIST's official outcomes, from the CSF 2.0 Reference Tool export | Identifiers that don't exist; CSF 1.1 identifiers, with where NIST moved them; outcome text that was changed |
| **Your sources and records** | The documents and records you give it | Citations that point to a document or section that doesn't exist; an open risk item cited as a working control; claims that disagree with your inventory or requirements |

SP 1353 is a draft guide with example prompts, not a set of rules. csf-verify's checks are its own
reading of those prompts, kept in versioned YAML profiles, and each one quotes the NIST passage it
comes from. [How csf-verify is validated](https://github.com/henriquebianco-hub/csf-verify/blob/main/docs/validation.md)
lists every rule with its NIST source, where it fires in the examples and the tests that cover it.

## AI is optional

**Every check works without AI and gives the same result every time.** If you want, add `--ai` to
have a model, local or hosted, judge one more thing: does each cited passage really support its
claim? AI findings are labeled "AI-assisted, advisory" and never decide whether a check passes.

| | What to know |
| --- | --- |
| **Benefit** | It catches citations that exist but say something else, such as a claim of "patches within 7 days" citing a procedure that says 30. Rule-based checks can't see this. |
| **Benefit** | A small local model is enough, and answers are cached, so a rerun asks no new questions. |
| **Risk: wrong answers** | A model can flag a sound citation or miss a bad one. That is why AI findings are advisory and quote the passage, so the reviewer can judge. |
| **Risk: privacy** | A hosted model receives the cited passages and claims. A local model (Ollama, llama.cpp, LM Studio) keeps everything on your computer. Without `--ai`, nothing is sent anywhere. |
| **Risk: repeatability** | The same file can get a different AI answer on another model or another day. Deterministic findings never change. |
| **Risk: prompt injection** | Text inside a source document could try to steer the model. The model only labels support and can't change any other finding, which limits the harm. |

The safeguards are built in: AI is off by default, its findings sit in their own layer, they never
change or remove a deterministic finding or the exit status, and the report records the model
and the prompt version. See [Optional AI-assisted checks](https://github.com/henriquebianco-hub/csf-verify/blob/main/docs/guide/ai.md).

## Measured results

csf-verify is tested on real AI output, not only on examples with planted mistakes. Each model was
given NIST's Use Case 2 full prompt, unmodified, with NIST's fictional Halverston Community Bank
files as attachments, and its workbook was checked by csf-verify. Claude judged each finding first,
and the maintainer confirmed each one.

**Cloud models (Claude, December 16, 2026).** The workbooks are in
[`tests/fixtures/real-model-output/`](https://github.com/henriquebianco-hub/csf-verify/blob/main/tests/fixtures/real-model-output/README.md),
and every finding's hand check is in
[`hand-check.csv`](https://github.com/henriquebianco-hub/csf-verify/blob/main/tests/fixtures/real-model-output/hand-check.csv).

| Model | Findings, csf-verify 1.0.2 | Findings, csf-verify 1.1.0 | Hand check |
| --- | --- | --- | --- |
| Claude Opus 5.5 | 16 | 1 | The 1 that remains is debatable and worth a look; the other 15 were false alarms |
| Claude Sonnet 5.5 | 7 | 0 | All 7 were false alarms |
| Claude Haiku 5.5 | 8 | 0 | All 8 were false alarms |

- **False alarms.** csf-verify 1.0.2 raised 31 findings on the three answers, and 30 were false
  alarms. The rules were fixed (see the [changelog](https://github.com/henriquebianco-hub/csf-verify/blob/main/CHANGELOG.md))
  and 1.1.0 raises only the debatable one.
- **Misses.** The hand check found 3 points csf-verify does not flag: one minor (ratings on
  Category rows) and two debatable "Strength" ratings. These are judgment calls left to the
  reviewer.
- **Mistakes caught.** 16 kinds of mistake the prompt forbids, planted into each real answer
  (48 in all), are all caught. A test runs this on every change.

**Local models (CPU only, December 17 and 18, 2026).** Same prompt and files, on a 32 GB desktop.

| Model | Rows (of 106) | Findings | Hand check |
| --- | --- | --- | --- |
| qwen3.5:4b, thinking on | 106 | 108 | All true |
| qwen3.5:4b, thinking off | 105 (one skipped) | 106 | All true |
| gemma4:e4b | 87 (cut off) | 25 | All true |
| qwen3.5:9b | 84 (cut off) | 56 | 54 true, 2 debatable |
| Qwen4-35B-A3B | 95 (cut off) | 24 | 19 true, 5 false alarms (fixed in 1.1.0) |
| Qwen4-35B-A3B, prompt split by Function (a variant, not NIST's method) | 106 | 34 | 32 true, 2 false alarms (fixed in 1.1.0) |

These are the first errors csf-verify caught in real AI output that nobody planted: a missing
rating scale, citations to keys the answer's own register lacks, a self-check that claimed every
citation resolves when two did not, and rows lost when the answer was cut off. The small models
were checked before 1.1.0, at commit `189061e`. Every run, what was caught and what was missed is
on the [measured results](https://henriquebianco-hub.github.io/csf-verify/measured-results/) page.

**What these numbers don't show yet.** Claude judged the findings first and one person, the
maintainer, confirmed each one, on one fictional bank, for one use case. Each model ran once. More
models, the other two use cases, repeat runs and a second human reviewer are planned. Anyone can repeat
the test: the prompt is in
[`reference/nist-sp1353-ipd/`](https://github.com/henriquebianco-hub/csf-verify/tree/main/reference/nist-sp1353-ipd)
and the bank's files are in
[`examples/nist-sp1353-halverston/`](https://github.com/henriquebianco-hub/csf-verify/tree/main/examples/nist-sp1353-halverston).

## Quick start

**No install:** open https://henriquebianco-hub.github.io/csf-verify/app/, choose the SP 1353 use
case your analysis follows, pick your own files and select **Run the checks**. The checks run inside the browser tab, so your files are not uploaded
anywhere.

**Command line:** install it from [PyPI](https://pypi.org/project/csf-verify/) with
[uv](https://docs.astral.sh/uv/) (or `pipx install csf-verify`) and run the demo:

```bash
uv tool install csf-verify
csf-verify demo --out demo-report
```

Open `demo-report/report.html` in any browser. The demo is an ordinary `csf-verify check` on
example files it copies to `demo-report/example-files/`, and it prints the command so you can run
it yourself. The fictional AI-generated analysis has
[20 planted mistakes](https://github.com/henriquebianco-hub/csf-verify/blob/main/examples/device-lifecycle/README.md).

To work from the source instead (Python 3.11 or newer):

```bash
git clone https://github.com/henriquebianco-hub/csf-verify && cd csf-verify
uv sync
uv run csf-verify demo --out demo-report
```

To open the browser page locally, double-click `csf-verify-ui.cmd` (Windows), run
`./csf-verify-ui.sh` (macOS, Linux) or `uv run csf-verify ui`. See
[Use the browser page](https://github.com/henriquebianco-hub/csf-verify/blob/main/docs/guide/web.md).

![The browser page's Report tab after checking the example: the summary, download buttons and the report](https://raw.githubusercontent.com/henriquebianco-hub/csf-verify/main/docs/images/app-report.png)

### Check your own analysis

A Use Case 2 analysis (an XLSX on NIST's Organizational Profile template, with "Source register"
and "Assumptions & evidence gaps" sheets):

```bash
csf-verify check my-analysis.xlsx --use-case uc2 \
  --sources my-sources/ --register my-register.csv \
  --risk-register my-risk-register.xlsx --out my-report
```

A Use Case 3 analysis cites your own document keys, so declare them under `citations` in a
`csf-verify.org.yaml` and pass your requirements list with their priorities as
`--records requirements.csv` (see the [Use Case 3 example](https://github.com/henriquebianco-hub/csf-verify/blob/main/examples/device-lifecycle/uc3/README.md)):

```bash
csf-verify check my-target-profile.xlsx --use-case uc3 \
  --org-config csf-verify.org.yaml --records requirements.csv --out my-report
```

A Use Case 1 governance review is a written report: pass it as `.docx` or `.md`, with the
documents it rests on and an org config that says how it cites them (see the
[Use Case 1 example](https://github.com/henriquebianco-hub/csf-verify/blob/main/examples/device-lifecycle/uc1/README.md)):

```bash
csf-verify check my-governance-review.docx --use-case uc1 \
  --sources my-sources/ --org-config csf-verify.org.yaml --out my-report
```

If the analysis was made with NIST's shorter slide prompt rather than the full prompt, add
`--prompt-variant abbreviated`: csf-verify then applies only the rules that prompt states.

The command writes `report.html`, `report.md`, `findings.json`, `findings.sarif` and an
annotated copy of the analysis (`<name>.annotated.xlsx`), and exits with status 1 when it finds
errors, so it can gate a pipeline. Every rule is listed, with its NIST source, in the
[rule reference](https://github.com/henriquebianco-hub/csf-verify/blob/main/docs/rules/index.md);
`csf-verify rules explain <rule-id>` shows one. The
[user guide](https://github.com/henriquebianco-hub/csf-verify/blob/main/docs/guide/index.md)
covers installing, preparing your files, reading the report and what to do when something goes
wrong. Documentation site: https://henriquebianco-hub.github.io/csf-verify/.

## Features

- **A report a reviewer can act on.** One self-contained HTML file opens with the result ("Do not
  rely on this analysis yet: 17 errors to resolve"), then summary tiles, charts by CSF Function
  with a table view, and filterable, sortable findings. Each finding shows the cell, its text,
  the rule, and the NIST passage the rule comes from. It opens offline, makes no network
  requests, follows your light or dark setting, prints cleanly, and records every input's SHA-256
  so it can be filed as audit evidence.
- **Your spreadsheet, annotated.** A copy of the analysis with each finding written next to the
  cell it concerns. Your original file is never changed.
- **For pipelines too.** Markdown, JSON, and SARIF 2.1.0 (`findings.sarif`) so findings show in
  GitHub code scanning and other CI tools. Same inputs, byte-identical output.
- **All three SP 1353 use cases**, with the full and the shorter slide prompts.
- **The official CSF 2.0 Core**, from NIST's CSF 2.0 Reference Tool export. An outdated CSF 1.1
  identifier is reported with where NIST moved it.
- **CSF identifiers in any file.** `--use-case ids` checks only the CSF outcome identifiers in a
  file that did not come from an SP 1353 prompt, such as a gap analysis or implementation plan
  (.xlsx, .csv, .docx, .md, .txt, .json): made-up IDs, CSF 1.1 IDs and IDs from other catalogs
  ([guide](https://henriquebianco-hub.github.io/csf-verify/guide/identifiers-only/)).
- **Community Profiles.** Works with Target Profiles that start from 9 of NIST's 16 CSF 2.0
  Community Profiles as they are ([review and record](https://github.com/henriquebianco-hub/csf-verify/blob/main/docs/guide/community-profiles.md)).
- **Optional AI-assisted checks** with a local model or your own API key for a hosted provider
  (see [AI is optional](#ai-is-optional)).
- **Your own rules.** Extension profiles add rules beyond NIST, off by default and always labeled
  "Extension, not NIST guidance". None ships.
- **Runs on your machine** or in your browser tab. Your documents are never uploaded anywhere.

![One finding in the report: the cell, its text, the rule and the NIST passage it comes from](https://raw.githubusercontent.com/henriquebianco-hub/csf-verify/main/docs/images/report-finding.png)

## Data sources

Everything csf-verify checks against is public NIST material, pinned with SHA-256 so a report can
be traced to the exact files it used.

| Source | What it is used for | Where |
| --- | --- | --- |
| NIST CSF 2.0 Core, from the CSF 2.0 Reference Tool export | Outcome identifiers and text, CSF 1.1 to 2.0 moves | [`reference/nist-csf-2.0/`](https://github.com/henriquebianco-hub/csf-verify/tree/main/reference/nist-csf-2.0) |
| NIST Privacy Framework 1.0 Core, from the Cybersecurity and Privacy Reference Tool export | Privacy Framework outcome identifiers and text, for community profiles that select them (Genomic Data) | [`reference/nist-privacy-framework-1.0/`](https://github.com/henriquebianco-hub/csf-verify/tree/main/reference/nist-privacy-framework-1.0) |
| NIST SP 1353 (Initial Public Draft, August 19, 2026): the PDF's prompts and the full prompts from its supplemental files | The checks for each use case; every rule quotes its passage | [`reference/nist-sp1353-ipd/`](https://github.com/henriquebianco-hub/csf-verify/tree/main/reference/nist-sp1353-ipd) |
| NIST's CSF 2.0 Organizational Profile template (from SP 1353's supplemental files) | Column layout for Use Cases 2 and 3 | [`reference/nist-sp1353-ipd/`](https://github.com/henriquebianco-hub/csf-verify/tree/main/reference/nist-sp1353-ipd) |
| NIST's fictional Halverston Community Bank files | A second example, and the input for the measured results | [`examples/nist-sp1353-halverston/`](https://github.com/henriquebianco-hub/csf-verify/tree/main/examples/nist-sp1353-halverston) |

NIST's files are included unmodified, with credit, and are not covered by this project's license.
`scripts/build_core.py` rebuilds the Core snapshot from NIST's export. The device-lifecycle
example is fictional and written for this project.

## Limitations

- **Its full checks need an SP 1353 analysis.** csf-verify fully checks the three outputs SP
  1353 describes: a Use Case 1 governance report and Use Case 2 or 3 profiles on NIST's
  Organizational Profile template. For other CSF work, such as a free-form gap analysis, an
  implementation plan or another vendor's template, `--use-case ids` checks only that every CSF
  identifier in the file is real in CSF 2.0; nothing else in the file is checked.
- **A clean report is not proof the analysis is right.** It means the checks that ran found
  nothing. Whether a rating is correct in substance is still the reviewer's call.
- **Some prompt requirements have no check**, because they need judgment rather than a rule.
  [Known limitations](https://github.com/henriquebianco-hub/csf-verify/blob/main/docs/guide/known-limitations.md#f8-prompt-requirements-with-no-check)
  lists them.
- **Some uncited claims after "No ..." pass**, and some two-part absence statements are flagged.
- **SP 1353's prompts and NIST's template disagree in places**, such as rows the template marks as
  excluded. csf-verify follows the prompt.
- **Checks against your records need your files.** Without `--sources`, `--register` or
  `--records`, those checks don't run, and the report says so in a "Checks not run" box.

[Known limitations](https://github.com/henriquebianco-hub/csf-verify/blob/main/docs/guide/known-limitations.md)
lists each one, what to do about it when you review a report, and the plan.

## Roadmap

| Release | Scope |
| --- | --- |
| v0.1 to v0.6 | Use Cases 1 to 3, CSF Core checks, interactive HTML report, annotated workbook, SARIF, user guide, browser page, optional AI-assisted checks |
| v1.0 | Core from NIST's CSF 2.0 Reference Tool export, CSF 1.1 identifier messages, community profiles review; public repository and documentation site |
| v1.1 | Hardening on real AI output from Claude and local models: fewer false alarms, a check that cited policy sections exist, citation keys from the answer's own register, the split-by-Function prompt variant labelled in every report (not NIST's method), and a result line, summary tiles and chart tables in the report |
| v1.2 | Check that a Target Profile covers the outcomes its community profile selects (from NIST's Community Profile template); check only the CSF identifiers in any file (`--use-case ids`); a friendlier browser page; three more prompt checks and fixes for known limitations F3 and F5 |
| v1.3 | NIST Privacy Framework outcomes, for the Genomic Data community profile |
| v1.4 | Easier reports for reviewers: findings grouped by CSF Function, a printer-friendly report to file as PDF stamped with the date and version, and a list of the prompt requirements csf-verify does not check, from a map of every sentence in NIST's prompts |
| v1.5 | Informative references: each cited control (such as SP 800-53 AC-2) exists and maps to its outcome in NIST's published mappings |
| v1.6 | Checkable quotes, if a test on real models supports it: the AI quotes the sentence behind each citation, and csf-verify confirms the quote is in the cited document. Opt-in and labelled as a variant of NIST's prompt |
| Later | Official CSF 2.0 translations; more measured results (models, use cases, repeat runs) |

What each release must ship, item by item: the [release checklist](https://github.com/henriquebianco-hub/csf-verify/blob/main/docs/release-checklist.md).

## Citing csf-verify

If you use csf-verify in research or an audit methodology, please cite the version you used. The
repository's [`CITATION.cff`](https://github.com/henriquebianco-hub/csf-verify/blob/main/CITATION.cff)
has the details, and GitHub's "Cite this repository" button formats it for you.

## Privacy, security and contributing

- [Reporting a problem](https://github.com/henriquebianco-hub/csf-verify/blob/main/docs/guide/reporting-a-problem.md): found a wrong or missed finding, or an error? Run the check again with `--report-bug` for a summary to attach to an issue, with no text from your files.
- [Privacy](https://github.com/henriquebianco-hub/csf-verify/blob/main/docs/PRIVACY.md): csf-verify runs on your computer and sends nothing anywhere unless you turn on `--ai` with a hosted provider.
- [Security policy](https://github.com/henriquebianco-hub/csf-verify/blob/main/docs/SECURITY.md): how to report a vulnerability privately.
- [Contributing](https://github.com/henriquebianco-hub/csf-verify/blob/main/docs/CONTRIBUTING.md) and [code of conduct](https://github.com/henriquebianco-hub/csf-verify/blob/main/docs/CODE_OF_CONDUCT.md).

## License

Apache-2.0. See [LICENSE](https://github.com/henriquebianco-hub/csf-verify/blob/main/LICENSE) and [NOTICE](https://github.com/henriquebianco-hub/csf-verify/blob/main/NOTICE). NIST material in `reference/` and
`examples/nist-sp1353-halverston/` is NIST's work, included unmodified with credit, and is not
covered by this license.

csf-verify is an independent project, not affiliated with or endorsed by NIST.
