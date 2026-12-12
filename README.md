# csf-verify

**Check AI-generated NIST CSF 2.0 analyses before you rely on them.**

Organizations increasingly use AI to map their policies and evidence to the NIST Cybersecurity
Framework 2.0. NIST's draft [SP 1353](https://csrc.nist.gov/pubs/sp/1353/ipd) shows how, with three
use cases and example prompts, and says that AI-generated content "should always be reviewed by
qualified personnel." csf-verify helps that reviewer. It runs checks derived from SP 1353's three
use cases and the CSF 2.0 Core on an AI-generated analysis:

1. what the SP 1353 prompt for its use case asks for (rows, columns, statuses, citations),
2. the official CSF 2.0 Core, and
3. the organization's own sources and system of record,

and produces a report that lists every finding, the check behind it, and the NIST text that check
is derived from. SP 1353 is a draft guide with example prompts, not a set of rules; csf-verify's
checks are its own reading of those prompts, and each one quotes the passage it comes from.

> **Status: v1.0.2.** Use Case 1 (Governance Review), Use Case 2 (Current State Profile) and
> Use Case 3 (Target State Profile) work end to end, from the command line or a browser page, with
> optional AI-assisted checks. Documentation: https://henriquebianco-hub.github.io/csf-verify/. Browser page, nothing to install:
> https://henriquebianco-hub.github.io/csf-verify/app/. See the [product spec](https://github.com/henriquebianco-hub/csf-verify/blob/main/docs/product-spec.md) and
> [technical design](https://github.com/henriquebianco-hub/csf-verify/blob/main/docs/technical-design.md).

New here? The [user guide](https://github.com/henriquebianco-hub/csf-verify/blob/main/docs/guide/index.md) explains what csf-verify is for, how to install
it, how to prepare your files and read the report, and what to do when something goes wrong.
[How csf-verify is validated](https://github.com/henriquebianco-hub/csf-verify/blob/main/docs/validation.md) shows, for every rule, its NIST source, where it
fires in the examples and the tests that cover it. To browse all of it as a website, run
`uv run zensical serve` and open http://localhost:8000.

## Quick start

Install it from [PyPI](https://pypi.org/project/csf-verify/) with
[uv](https://docs.astral.sh/uv/) (or `pipx install csf-verify`) and run the demo:

```bash
uv tool install csf-verify
csf-verify demo --out demo-report
```

To work from the source instead (Python 3.11 or newer):

```bash
git clone https://github.com/henriquebianco-hub/csf-verify && cd csf-verify
uv sync
uv run csf-verify demo --out demo-report
```

Open `demo-report/report.html` in any browser. The demo is an ordinary `csf-verify check` on
example files it copies to `demo-report/example-files/`, and it prints the command so you can run
it yourself. The fictional AI-generated analysis has
[20 planted mistakes](https://github.com/henriquebianco-hub/csf-verify/blob/main/examples/device-lifecycle/README.md).

### Prefer a page to the command line?

Open https://henriquebianco-hub.github.io/csf-verify/app/: nothing to install. Or double-click `csf-verify-ui.cmd` (Windows) or run `./csf-verify-ui.sh` (macOS, Linux), or
`uv run csf-verify ui`. A page opens in your browser: pick your files, select **Run the checks**,
and read or download the same reports. The checks run inside the browser tab, so your files are
not uploaded anywhere. If Python is missing, the launcher links to the download page. See
[Use the browser page](https://github.com/henriquebianco-hub/csf-verify/blob/main/docs/guide/web.md).

### Command line

To check your own Use Case 2 analysis (an XLSX on NIST's Organizational Profile template, with
"Source register" and "Assumptions & evidence gaps" sheets):

```bash
uv run csf-verify check my-analysis.xlsx --use-case uc2 \
  --sources my-sources/ --register my-register.csv \
  --risk-register my-risk-register.xlsx --out my-report
```

A Use Case 3 analysis cites your own document keys, so declare them under `citations` in a
`csf-verify.org.yaml` and pass your requirements list with their priorities as
`--records requirements.csv` (see the [Use Case 3 example](https://github.com/henriquebianco-hub/csf-verify/blob/main/examples/device-lifecycle/uc3/README.md)):

```bash
uv run csf-verify check my-target-profile.xlsx --use-case uc3 \
  --org-config csf-verify.org.yaml --records requirements.csv --out my-report
```

A Use Case 1 governance review is a written report: pass it as `.docx` or `.md`, with the
documents it rests on and an org config that says how it cites them (see the
[Use Case 1 example](https://github.com/henriquebianco-hub/csf-verify/blob/main/examples/device-lifecycle/uc1/README.md)):

```bash
uv run csf-verify check my-governance-review.docx --use-case uc1 \
  --sources my-sources/ --org-config csf-verify.org.yaml --out my-report
```

If the analysis was made with NIST's shorter slide prompt rather than the full prompt, add
`--prompt-variant abbreviated`: csf-verify then applies only the rules that prompt states.

The command writes `report.html`, `report.md`, `findings.json`, `findings.sarif` and an
annotated copy of the analysis (`<name>.annotated.xlsx`), and exits with status 1 when
it finds errors, so it can gate a pipeline. Every rule is listed, with its NIST source, in the
[rule reference](https://github.com/henriquebianco-hub/csf-verify/blob/main/docs/rules/index.md); `csf-verify rules explain <rule-id>` shows one.

## Features

- Reads the AI output as Excel or CSV on NIST's CSF 2.0 Organizational Profile template (Use
  Cases 2 and 3), or as a Word or Markdown report (Use Case 1).
- Checks identifiers and outcome text against the CSF 2.0 Core, built from NIST's CSF 2.0
  Reference Tool export. An outdated CSF 1.1 identifier is reported with where NIST moved it.
- Works with Target Profiles that start from 9 of NIST's 16 CSF 2.0 Community Profiles as they
  are ([review and record](https://github.com/henriquebianco-hub/csf-verify/blob/main/docs/guide/community-profiles.md)).
- Baseline checks are derived from the SP 1353 prompts and the CSF 2.0 Core, kept in versioned
  YAML profiles, each quoting the NIST passage it comes from.
- Optional extension profiles for rules beyond NIST (none ships), off by default and always
  labeled "Extension, not NIST guidance".
- An interactive report for reviewers in a single HTML file: summary charts by CSF Function,
  filterable and sortable findings, and a detail view for each finding with the rule, its NIST
  source and the cell it refers to. It opens offline, makes no network requests, and can be filed
  as audit evidence.
- Also Markdown, machine-readable JSON, and SARIF 2.1.0 (`findings.sarif`) so findings show in
  GitHub code scanning and other CI tools, and an annotated copy of your spreadsheet with each
  finding written next to the cell it concerns (your original file is never changed).
- Optional AI-assisted checks (`--ai`): does each cited passage really support its claim? Works
  with a small local model through Ollama or llama.cpp (nothing leaves your computer) or your own
  API key for a hosted provider. Off by default; every core check works without AI.
- Runs on your own machine. Your documents are never uploaded anywhere.

## Known limitations

Some audit findings are still open: some uncited claims after "No ...", how the two Use Case 3
profiles read Assumptions note (a), prompt requirements with no check, and places where the
SP 1353 prompts and NIST's template disagree. [Known limitations](https://github.com/henriquebianco-hub/csf-verify/blob/main/docs/guide/known-limitations.md)
lists each one, what to do about it when you review a report, and the plan.

## Roadmap

| Release | Scope |
| --- | --- |
| v0.1 | Use Case 2 (Current State Profile), CSF Core checks, interactive HTML report, JSON and Markdown reports, demo example |
| v0.2 | Use Case 3 (Target State Profile), abbreviated-prompt profiles, annotated workbook, SARIF, dark theme |
| v0.3 | User guide, privacy and security pages, validation showcase (every rule with examples and tests) |
| v0.4 | Use Case 1 (Governance Review) |
| v0.5 | Web interface: the same checks in a page that runs in your browser, with no install and no upload; also `csf-verify ui` to open it locally |
| v0.6 | Optional AI-assisted checks, with any provider or a local model |
| v1.0 | Core from NIST's CSF 2.0 Reference Tool export, CSF 1.1 identifier messages, community profiles review; public repository and documentation site |
| v1.1 | Check that a Target Profile covers the outcomes its community profile selects (from NIST's Community Profile template) |
| v1.2 | NIST Privacy Framework outcomes, for the Genomic Data community profile |
| v1.3 | Easier reports for reviewers: a cleaner results page with the summary first, findings grouped by CSF Function and filtered by severity; a printer-friendly report to file as PDF, dated and stamped with the csf-verify version; charts of findings by Function and of CSF Core coverage |
| v1.4 | Informative references: each cited control (such as SP 800-53 AC-2) exists and maps to its outcome in NIST's published mappings |
| Later | Official CSF 2.0 translations (with NIST's permission); CSA and CRI catalogs if their terms allow |

## Privacy, security and contributing

- [Reporting a problem](https://github.com/henriquebianco-hub/csf-verify/blob/main/docs/guide/reporting-a-problem.md): found a wrong or missed finding, or an error? Run the check again with `--report-bug` for a summary to attach to an issue, with no text from your files.
- [Privacy](https://github.com/henriquebianco-hub/csf-verify/blob/main/docs/PRIVACY.md): csf-verify runs on your computer and sends nothing anywhere.
- [Security policy](https://github.com/henriquebianco-hub/csf-verify/blob/main/docs/SECURITY.md): how to report a vulnerability privately.
- [Contributing](https://github.com/henriquebianco-hub/csf-verify/blob/main/docs/CONTRIBUTING.md) and [code of conduct](https://github.com/henriquebianco-hub/csf-verify/blob/main/docs/CODE_OF_CONDUCT.md).

## License

Apache-2.0. See [LICENSE](https://github.com/henriquebianco-hub/csf-verify/blob/main/LICENSE) and [NOTICE](https://github.com/henriquebianco-hub/csf-verify/blob/main/NOTICE). NIST material in `reference/` and
`examples/nist-sp1353-halverston/` is NIST's work, included unmodified with credit, and is not
covered by this license.

csf-verify is an independent project, not affiliated with or endorsed by NIST.
