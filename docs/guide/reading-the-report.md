# Reading the report

`report.html` is a single file. Open it in any browser by double-clicking. It works offline, never
contacts the internet, and can be printed, saved as PDF or attached to an audit file.

## Top to bottom

1. **Result.** One line that answers "can I rely on this analysis yet?":
   - *Do not rely on this analysis yet: N errors to resolve*, with how many rows have an error;
   - *No errors. N warnings for the reviewer to look at*; or
   - *No errors or warnings from the checks that ran*, which is still not a compliance
     determination (see [What a clean report means](#what-a-clean-report-means)).

   Only baseline and extension findings decide it, the same ones that decide the exit status.
   AI-assisted findings are advisory and never change it.
2. **Summary.** Tiles for rows checked, rows with an error, findings by severity and checks not
   run (and AI-assisted findings, when `--ai` ran), then the findings by layer. If any check
   could not run because an input was missing, a **Checks not run** box lists each one and what
   it needs. No finding from a check that didn't run is not a pass.
3. **Charts.**
   - *Rows by Function:* for GV, ID, PR, DE, RS and RC, how many rows have findings.
   - *Outcome map:* one square per row of the analysis, shaded by its most serious finding. It
     shows at a glance where the problems cluster.
   - *Top rules:* the rules that fired most often, which often points to one systematic mistake.

   Click a bar or a square to filter the table to those rows. **View as table** under a chart
   shows the same numbers as a table.
4. **Findings table.** One line per finding: the outcome, the cell, severity, layer, rule and a
   short message. Filter by Function, Category, outcome, severity, layer or rule, search the text,
   or sort by any column. The count above the table always shows how many findings match.
5. **Finding details.** Click a finding's number. You'll see the exact cell (sheet, column, row),
   the cell's text, the official CSF outcome text, the rule, and the NIST document, section and
   quote the rule comes from. Each finding has its own link (`report.html#finding-…`) that stays
   the same when you re-run the check, so you can paste it into a ticket.
6. **Run and inputs.** Every input file with a SHA-256 fingerprint, and the tool, profile and
   Core versions used, so anyone can confirm later exactly what was checked.

Everything works with the keyboard and with a screen reader. Severity is always shown with a
word and a symbol as well as a color. The report follows your system's light or dark setting (the
**Theme** button switches it while the page is open), and prints in light mode.

## Severity

| Severity | Symbol | Meaning |
| --- | --- | --- |
| Error | ✕ | The analysis breaks a rule the prompt states, or contradicts your records. Fix it before relying on the analysis. |
| Warning | ! | Something the prompt asks for looks off, such as a word limit, wording or order. Worth a look; it may be acceptable. |
| Info | i | For awareness only. |

Each rule's severity is set in its profile and shown in the [rule reference](../rules/index.md).

## Layer

| Layer | Meaning |
| --- | --- |
| Baseline | Checks derived from the SP 1353 prompts and the CSF 2.0 Core. Every baseline finding quotes the NIST passage its check comes from. |
| Extension | Rules beyond NIST, from an extension profile you chose to apply. Labeled "Extension, not NIST guidance". None ships with csf-verify. |
| AI-assisted (advisory) | From the optional `--ai` checks. Always labeled as advisory, and never replaces a baseline finding. |

## What a clean report means

No findings means the analysis passes the checks derived from its SP 1353 prompt and agrees with the files
you supplied. It doesn't mean the analysis is correct in substance, and it says nothing about
whether your organization is compliant. If the summary has a **Checks not run** box, those checks
were not applied at all (see [Preparing your inputs](inputs.md)).

## The other outputs

- **`report.md`:** the same content as plain text.
- **`<analysis>.annotated.xlsx`:** a copy of your spreadsheet. Cells with findings are shaded by
  severity, a "csf-verify findings" column on the profile sheet lists each row's findings, and a
  "csf-verify findings" sheet lists them all. Your original file is never changed.
- **`findings.json`:** every finding with its rule, location and source, for scripts and
  dashboards.
- **`findings.sarif`:** the standard format for code-analysis results. Upload it to GitHub code
  scanning, or open it in VS Code with the SARIF Viewer extension.

To produce the reports again from a saved `findings.json` (for example in another format), use
`csf-verify report findings.json --out folder`. Add `--analysis my-analysis.xlsx` to rebuild the
annotated workbook.

## Exit codes

For scripts and pipelines, `csf-verify check` exits with:

| Code | Meaning |
| --- | --- |
| 0 | Finished, and no finding at or above the `--fail-on` severity (default: error) |
| 1 | Finished, with at least one such finding |
| 2 | Could not run: a problem with the command or the input files; the message says what |

Use `--fail-on warning` to fail on warnings too, or `--fail-on none` to always exit 0 when the
check runs.

Every deterministic finding counts toward the exit code, including findings labeled
"Extension, not NIST guidance". The system-of-record comparisons (`records-agree`) are such
extension checks: they run only when your `csf-verify.org.yaml` declares `record_checks`, and
their findings are errors, so a mismatch fails `--fail-on error`. Only AI-assisted findings never
affect the exit code.
