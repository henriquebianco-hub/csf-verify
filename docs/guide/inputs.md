# Preparing your inputs

Only the analysis itself is required. Each extra file you supply turns on more checks. If you
leave a file out, the checks that need it don't run, and the report lists them under
**Checks not run** with the option that would turn each one on. Give csf-verify everything you
have.

| File | Option | Turns on |
| --- | --- | --- |
| The AI-generated analysis | (first argument) | Row set and order, CSF Core IDs and text, allowed values, blank cells, word limits, citation format, wording; for Use Case 1, the report's sections, statuses and status matrix |
| Your source register | `--register <file>` | Whether every source the analysis lists is one of your documents |
| Your source documents | `--sources <folder or file>` (repeatable) | With `--register`: whether every document in your register was actually supplied. In Use Case 1: whether every cited section, control and risk exists |
| Your risk register | `--risk-register <file>` | Whether an open risk is being used as evidence of a working control |
| A community profile (Use Case 3) | `--community-profile <file>` | Whether the Target Profile includes every outcome the community profile selects |
| System of record (inventory, requirements) | `--records <file>` (repeatable) | Whether claims agree with your records; in Use Case 3, the Mandatory priority floor |
| Organization config | `--org-config <file>` | Your own citation keys (needed for Use Cases 1 and 3, and for Use Case 2 when your documents are not cited as `POL-`, `RR-` and `INT-` IDs), the assessment date, record comparisons. Without declared keys, the citation checks are listed under **Checks not run** |

## The analysis

The analysis is what the AI produced by following an SP 1353 prompt. For a file that did not
come from one, see [Check CSF identifiers in any file](identifiers-only.md).

- **Format:** Excel (`.xlsx`) or CSV.
- **Layout:** NIST's
  [CSF 2.0 Organizational Profile template](https://www.nist.gov/cyberframework/csf-20-profiles),
  which the SP 1353 prompts ask for. csf-verify looks for the sheet named
  "Current and Target Profile"; if there isn't one, it uses the first sheet with CSF outcome IDs in
  column A.
- **Rows:** a sheet may have at most 200,000 rows. A formatting-only cell far below the data
  makes the sheet look enormous to the reader; remove that formatting and try again.
- **Header:** the header row is detected from the template's column names, so a title row above it
  is skipped instead of being read as the header.
- **Formulas:** csf-verify reads the value a spreadsheet application last calculated. A workbook
  whose formula cells have no cached value is rejected with a clear error; open and save it in
  Excel/LibreOffice, or paste the values.
- **Columns:** the template's columns A to S. Column A holds the outcome ID (such as `GV.OC-01`)
  and column B its description. A CSV export works if it keeps the template's column headers.
- **Other parts of the response:** the SP 1353 prompts also ask for a source register, an
  assumptions table and, in Use Case 2, a verification section. Keep them as sheets in the same
  workbook named "Source register", "Assumptions & evidence gaps" (Use Case 3:
  "Assumptions & Evidence Gaps") and "Verification", and csf-verify finds them. If they are separate
  files, pass them with `--ai-register` and `--assumptions`.

### A Use Case 1 report

Use Case 1 answers with a written report, not a spreadsheet. Save it as Word (`.docx`) or
Markdown (`.md`); csf-verify reads it as a reviewer would:

- **Sections** are found by their headings: "Scope and evidence base", "Executive summary",
  "GV evaluation", "Governance breakdowns", "Governance risk implications" and an appendix
  "Status matrix". Numbering such as "3." or "Section 3:" is ignored, and Word's heading styles,
  Markdown `#` headings and short bold lines all count as headings.
- **One subsection per Category** inside the GV evaluation, each with a heading that names the
  Category ID, such as "Organizational Context (GV.OC)" or "GV.OC — Organizational Context".
- **The status** on a line starting `Status:` (for example `Status: Partial`), or in a two-cell
  table row `Status | Partial`. Everything else in the subsection is its supporting evidence.
- **The status matrix:** the first table in the appendix whose rows name Category IDs, with a
  "Status" column. A second table (or lines) such as `Aligned | The artifacts resolve
  consistently` is read as the legend.

Findings in a report point to the section and part (status or evidence); in a Markdown file
they also give the line.

NIST's own fictional example files, including a blank template, are in
[examples/nist-sp1353-halverston](https://github.com/henriquebianco-hub/csf-verify/blob/main/examples/nist-sp1353-halverston/NOTICE.md).

## Source documents

Option: `--sources`. Give a folder, a file, or several (`--sources a.docx --sources b.xlsx`).
Markdown, text, CSV, Excel, Word and PDF files are read.

A folder with the documents the AI was given: policies, standards, procedures, interview notes.
csf-verify reads `.md`, `.txt`, `.docx` and `.pdf` files. Together with `--register`, it checks
that every document in your register is really in the folder.

## Source register

Option: `--register`.

Your own list of sources, as a CSV with the columns `id,title,path,type`:

```csv
id,title,path,type
POL-ISP,Information Security Policy v3.2,information-security-policy.md,policy
INT-OPS,Operations interview notes,interview-notes.md,interview
```

`id` is the key the analysis cites. `path` is the file name inside the `--sources` folder.
csf-verify compares the source register the AI wrote with this one, by ID or by a close title
match, so it can spot a source the AI listed that you never supplied. (Whether each citation
appears in the AI's own register is checked from the analysis alone.)

## Risk register

Option: `--risk-register`.

CSV or Excel. csf-verify needs an ID column and a status column; by default it looks for columns
named `id` (or `ID`, `Risk ID`) and `status` (or `Status`). An entry whose status is Open,
In Progress, Planned or Not Started is treated as open. If your columns have other names, set them
in the organization config:

```yaml
risk_register:
  id_columns: ["Risk Ref"]
  status_columns: ["Current Status"]
```

## Community profile

Option: `--community-profile`. Use Case 3 only.

A [CSF 2.0 Community Profile](community-profiles.md) your Target Profile starts from, on NIST's
[draft Community Profile template](https://www.nist.gov/cyberframework/csf-20-profiles) (Excel),
or a CSV with the same column headers. csf-verify reads the "Community Profile" sheet (or the first
sheet with a "CSF 2.0 Core" column) and its "Priority" column:

- When any row has a Priority, an outcome is selected when its Priority is filled and is not "No"
  or "Not included". Any other value (High, 1, Yes, Implement later) selects it.
- When no row has a Priority, the file is a plain list: every outcome on it is selected. A CSV with
  one "CSF 2.0 Core" column of outcome IDs works this way.

Each selected outcome that the Target Profile leaves out (no row, or column C not "yes") is a
warning labeled "Extension, not NIST guidance". See
[community profiles](community-profiles.md#checking-a-target-profile-against-its-community-profile).

## System of record

Option: `--records`.

Any table of facts the analysis makes claims about: a device inventory, a requirements list, a
supplier list. Pass each file with its own `--records`. csf-verify names each set after its file,
so `inventory.csv` becomes the record set `inventory`.

- **Use Case 3 requirements:** name the file `requirements.csv` with at least the columns `id` and
  `priority`. csf-verify then checks that any outcome citing a Mandatory requirement is targeted at
  Mandatory.
- **Comparing claims with records:** declare which claim to look for and what the records must
  show in the organization config (below).

## Organization config

Option: `--org-config`.

A small YAML file, usually named `csf-verify.org.yaml`, for everything specific to your
organization. Nothing in it changes the checks derived from NIST's documents.

```yaml
organization: Example Corp
assessment_date: 2026-11-16

# Use Case 3 cites your own document keys. Describe each kind with a pattern whose
# "id" group is the key. Kinds: requirement, handbook, risk.
citations:
  patterns:
    requirement: '(?P<id>\bREQ-[0-9]{3})\b'
    handbook: '(?P<id>\bISP [0-9]+\.[0-9]+)'
    risk: '(?P<id>\bR-[0-9]{2})\b'

# Compare a claim in the analysis with your records.
record_checks:
  - id: supported-firmware
    description: "all devices run vendor-supported firmware"
    record_set: inventory          # from --records inventory.csv
    columns: [G, H]                # analysis columns to search for the claim
    claim_pattern: '\ball devices\b[^.]*\bsupported\b'
    field: support_end             # column in inventory.csv
    op: date_on_or_after           # also: date_after, equals, not_equals, in, not_in
    value: "{assessment_date}"
```

A Use Case 1 report cites "by document and locator (control ID, risk ID, or named section)", so
its kinds are `section`, `control` and `risk`; declare the ones the report uses. For `section`,
the `id` group names the document and a `locator` group the section, so csf-verify can check
that the section exists in that document:

```yaml
citations:
  patterns:
    section: '(?P<id>\b(?:Policy Handbook|Requirements))\s*§\s*(?P<locator>[0-9]+(?:\.[0-9]+)*)'
    control: '(?P<id>\bREQ-[A-Z]{2}-[0-9]{2})\b'
    risk: '(?P<id>\bR-[0-9]{2})\b'
```

Citation patterns are regular expressions, run on every cell. Python's `re` has no
execution timeout, so a pattern that nests a quantifier inside a quantified group (for example
`(a+)+`) or that is longer than 2,000 characters is rejected when the config loads. `claim_pattern`
under `record_checks` is checked the same way.

Working examples: [Use Case 2](https://github.com/henriquebianco-hub/csf-verify/blob/main/examples/device-lifecycle/csf-verify.org.yaml) and
[Use Case 3](https://github.com/henriquebianco-hub/csf-verify/blob/main/examples/device-lifecycle/uc3/csf-verify.org.yaml) and
[Use Case 1](https://github.com/henriquebianco-hub/csf-verify/blob/main/examples/device-lifecycle/uc1/csf-verify.org.yaml).

## Full or abbreviated prompt

By default csf-verify applies the rules of NIST's full prompts (the "Use Case N - Full
Prompt.txt" files). If the analysis was made with the shorter slide prompt printed in the SP 1353
PDF, add `--prompt-variant abbreviated`; otherwise you'll get findings for rules that prompt
never asked for.

## Made with the prompt split by CSF Function

A local model with a short context window can run out of room before it finishes the whole Use
Case 2 answer (one run stopped at 95 of 106 rows). A prompt runner can then send the same prompt
and attachments once per CSF Function (GV, ID, PR, DE, RS, RC), each time asking for that
Function's rows only, and merge the answers. This is a workaround, **not NIST's method**: SP 1353
gives one prompt for the whole answer.

A workbook made this way should carry a sheet named **Prompt variant** with a row
`Variant | split-by-function`. csf-verify reads it and labels the run in every output: a note at
the top of `report.html` and `report.md`, a "Prompt variant" line in the run details, the
annotated workbook's notes, `run.analysis_variant` in `findings.json` and `analysisVariant` in
the SARIF run properties. The checks themselves are the same, so the findings are comparable
cell by cell; the label is there so nobody reads a split run as NIST's prompt run as written.
Any other value, or the sheet without a `Variant` row, is labelled as an unnamed variant.
