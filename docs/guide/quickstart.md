# Quick start

This page assumes you have [installed csf-verify](install.md). The examples use `uv run csf-verify`,
as in a copy of the source; if you installed it from PyPI, type just `csf-verify`.

## 1. Run the demo

The demo checks a fictional AI-generated analysis that has mistakes planted on purpose, so you can
see what a report looks like before using your own files.

```bash
uv run csf-verify demo --out demo-report
```

The demo is an ordinary check, not a special mode. It copies the example files to
`demo-report/example-files/`, prints the exact `csf-verify check ...` command, and runs it. Open the
files to see what was checked, and run the printed command yourself (or change it) to get the same
reports. To get the example files without running anything, use
`uv run csf-verify examples --out my-examples`. `--clean` runs the corrected analysis, which has
no findings.

Open `demo-report/report.html` in any browser. You'll see a summary, charts, and a table of
findings. Click a finding's number to see the cell, the rule it breaks and the NIST text the rule
comes from. [Reading the report](reading-the-report.md) explains each part.

There are Use Case 1 and Use Case 3 demos too:

```bash
uv run csf-verify demo --use-case uc1 --out demo-uc1
uv run csf-verify demo --use-case uc3 --out demo-uc3
```

The examples, and a list of every planted mistake with the rule that catches it, are in
[examples/device-lifecycle](https://github.com/henriquebianco-hub/csf-verify/blob/main/examples/device-lifecycle/README.md) and its
[uc1](https://github.com/henriquebianco-hub/csf-verify/blob/main/examples/device-lifecycle/uc1/README.md) and
[uc3](https://github.com/henriquebianco-hub/csf-verify/blob/main/examples/device-lifecycle/uc3/README.md) folders.

## 2. Check your own Use Case 2 analysis

You need the analysis as an Excel workbook (or CSV) on NIST's Organizational Profile template.
The more of your own material you add, the more csf-verify can check:

```bash
uv run csf-verify check my-analysis.xlsx --use-case uc2 \
  --sources my-sources/ \
  --register my-register.csv \
  --risk-register my-risk-register.xlsx \
  --records my-inventory.csv \
  --out my-report
```

Only the analysis is required. [Preparing your inputs](inputs.md) explains each file and which
checks it enables.

## 3. Check a Use Case 3 analysis

Use Case 3 analyses cite your own document keys, so tell csf-verify what they look like in an
organization config file, and pass your requirements list:

```bash
uv run csf-verify check my-target-profile.xlsx --use-case uc3 \
  --org-config csf-verify.org.yaml \
  --records requirements.csv \
  --out my-report
```

Copy [the example config](https://github.com/henriquebianco-hub/csf-verify/blob/main/examples/device-lifecycle/uc3/csf-verify.org.yaml) as a starting
point.

## 4. Check a Use Case 1 governance review

Use Case 1 produces a written report rather than a spreadsheet. Save it as Word (`.docx`) or
Markdown (`.md`), give csf-verify the documents the review was based on, and say how the report
cites them in an organization config:

```bash
uv run csf-verify check my-governance-review.docx --use-case uc1 \
  --sources policy-handbook.docx --sources requirements.docx --sources risk-register.xlsx \
  --org-config csf-verify.org.yaml \
  --out my-report
```

`--sources` takes a folder or a file and can be repeated. Copy
[the example config](https://github.com/henriquebianco-hub/csf-verify/blob/main/examples/device-lifecycle/uc1/csf-verify.org.yaml) as a starting
point. [Preparing your inputs](inputs.md#a-use-case-1-report) explains what csf-verify looks for
in the report.

## 5. Made with NIST's short slide prompt?

If the analysis was produced with the abbreviated slide prompt from the SP 1353 PDF rather than
the full prompt, add `--prompt-variant abbreviated`. csf-verify then applies only the rules that
prompt states.

## What you get

| File | What it's for |
| --- | --- |
| `report.html` | The reviewer's report: open in any browser, works offline, can be printed or filed as evidence |
| `report.md` | The same findings as plain text, for tickets or email |
| `<analysis>.annotated.xlsx` | A copy of your spreadsheet with problem cells highlighted and each finding written beside its row; your original is not changed |
| `findings.json` | Every finding in a machine-readable form |
| `findings.sarif` | The findings for code-review and CI tools such as GitHub code scanning |

The command exits with status 0 when there are no errors, 1 when there are, and 2 when it could
not run (for example, the file isn't an analysis). See [exit codes](reading-the-report.md#exit-codes).
