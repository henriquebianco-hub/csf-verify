# Troubleshooting

When csf-verify can't run, it prints one message that starts with
`csf-verify could not check <file>:` and exits with status 2. Find the message below.

## Installing and starting

**`csf-verify: command not found`**
Inside the `csf-verify` folder, put `uv run` in front: `uv run csf-verify ...`. To use the plain
`csf-verify` command anywhere, run `uv tool install .` once from that folder.

**`uv: command not found` or `python3: command not found`**
Install [uv](https://docs.astral.sh/uv/getting-started/installation/) (it can install Python for
you) or [Python 3.11+](https://www.python.org/downloads/), then open a new terminal.

**The multi-line examples fail on Windows.**
The examples break long commands with `\`, which macOS and Linux understand. In PowerShell use a
backtick (`` ` ``) instead; in Command Prompt use `^`. Or type the whole command on one line.

## Problems with the analysis file

**`no sheet named 'Current and Target Profile' and no sheet with CSF outcome IDs`**
csf-verify couldn't find the profile table. Check that:

- you passed the analysis, not a source document or register;
- the outcome IDs (such as `GV.OC-01`) are in column A, as in NIST's template;
- in a CSV, the first column holds the IDs and the header row matches the template.

**`unsupported table format '.xls' (use .xlsx or .csv)`**
Open the file in Excel or LibreOffice and save it as `.xlsx` (Excel Workbook) or `.csv`.

**`not a readable Excel workbook (...)`**
The file is damaged, password-protected, or not really an Excel file. Open it in Excel, remove any
password, and save a fresh `.xlsx`.

**`not a readable Word file`, `not a readable PDF file`** (for a source document)
One of your source documents is damaged or is not what its extension says. Open it and save it
again, or remove it from the sources folder.

**`the text is neither UTF-8 nor Windows-1252`**
Save the CSV again as "CSV UTF-8 (Comma delimited)". Semicolon-separated CSV files (Excel's
default in many European and Latin American locales) and tab-separated "Unicode Text" files are
read as they are.

**`the source register is empty`**
The `--register` file has no rows. Check that you passed the right file.

**Note: "Source ... was not read" or "No text was found in source ..."**
csf-verify reads `.md`, `.txt`, `.csv`, `.xlsx`, `.docx` and `.pdf` sources. A `.doc`, `.pptx` or
image file, or a scanned PDF with no text layer, gives no text, so every citation found only in it
is reported as missing. Save it as `.docx` or as a PDF with text (run OCR first), and run again.

**`N formula cell(s) have no cached value`**
The workbook contains formulas that the application that wrote it did not calculate. Open it in
Excel or LibreOffice and save it (which stores the values), or paste the values, then run again.

**`sheet '...' has N rows; the limit is 200000`**
A formatting-only cell far below the data makes the sheet look enormous. Delete the empty rows
below the data, or clear their formatting, and save.

**`source register needs columns id, title, path, type`**
Your `--register` CSV needs a header row with exactly those column names. See
[Source register](inputs.md#source-register).

## Problems with the organization config

**A message about parsing, such as `while parsing a block mapping` or `expected the node content`**
The YAML has a syntax mistake. Usual causes: tabs instead of spaces, uneven indentation, or a
pattern with a backslash that isn't in single quotes. Put every pattern in single quotes, as in
the examples.

**`validation error for OrgConfig ... Extra inputs are not permitted`**
A key is misspelled or in the wrong place. The top-level keys are `organization`,
`assessment_date`, `citations`, `risk_register` and `record_checks`.

**`citation pattern 'requirement' needs a named group 'id'`**
Each pattern must mark the key with `(?P<id>...)`, for example `'(?P<id>\bREQ-[0-9]{3})\b'`.

**`... nests a quantifier inside a quantified group` or `... is longer than 2000 characters`**
The pattern could hang the run on a long cell. Simplify it, for example replace `(\w+)*` with
`\w*`, and keep patterns short.

## Problems with the options

**`Invalid value for --use-case`**
Use `uc1` (Governance Review), `uc2` (Current State Profile) or `uc3` (Target State Profile).

**`Invalid value for --prompt-variant`**
Use `full` (the default) or `abbreviated`.

## The report looks wrong

**Almost every row has a row-set or "missing" finding.**
The analysis probably follows a different use case. Use Case 2 lists the 106 Subcategories; Use
Case 3 lists all 134 rows, including Functions and Categories. Check `--use-case`.

**Findings for rules the prompt never asked for.**
If the analysis was made with the short slide prompt from the SP 1353 PDF, add
`--prompt-variant abbreviated`.

**A Use Case 1 or 3 analysis gets no citation findings at all, or every citation is flagged.**
Use Cases 1 and 3 cite your organization's own keys. Declare them under `citations` in the
[organization config](inputs.md#organization-config) and pass it with `--org-config`.

**A Use Case 1 report: every section is "missing", or no Category subsections are found.**
csf-verify finds sections by their headings (see [A Use Case 1 report](inputs.md#a-use-case-1-report)).
Check that the report uses headings (Word heading styles, Markdown `#`, or short bold lines) and
that each Category subsection's heading names its ID, such as "Policy (GV.PO)". A report pasted
as plain paragraphs has no headings to find.

**`unsupported report format` or `not a readable Word file`.**
Use Case 1 reads `.docx` and `.md`. Save the report from your editor as a Word document or as
Markdown; a `.doc`, `.pdf` or `.odt` file needs converting first.

**A mistake I know is there isn't reported.**
The check that catches it may need an input you didn't supply (for example `--records` or
`--risk-register`). Look for **Checks not run** in the report's summary: it lists each skipped
check and the option that turns it on. See also [Preparing your inputs](inputs.md). If you supplied everything, please report it: see
[Reporting a problem](reporting-a-problem.md).

**The report shows everything but the filters and search do nothing.**
JavaScript is turned off or blocked, for example in an email preview. The report is still complete
without it. Save the file and open it directly in a browser to get filtering.

## In a pipeline

**The job fails even though the report looks fine.**
`csf-verify check` exits with 1 when there are errors, by design. Use `--fail-on none` to report
without failing, or `--fail-on warning` to be stricter. Exit code 2 means the check could not run.

## Still stuck?

Run the same command with `--report-bug` (or select **Download a bug report** on the browser page)
and open an issue as described in [Reporting a problem](reporting-a-problem.md). The bug report
describes your files without their text, so you never need to attach real organizational
documents.
