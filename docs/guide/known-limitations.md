# Known limitations

An independent audit of v1.0.0 (December 2026) reported 14 findings. Releases 1.0.1 and 1.0.2 fixed six
of them: a bare Column H rating (F2), the Use Case 3 state that was matched anywhere in
Column N (F4), citation checks that were skipped without saying so (F6), the label on the
system-of-record checks (F7), documentation errors (F9), and outcome IDs from other catalogs read
as CSF IDs (F13). This page lists what is still open. For each item it says what happens, what to do
about it when you review a report, and what is planned.

Each item keeps the audit's number (F1 to F14), so you can match it to the audit report.

## Summary

| # | What happens | Status | Plan |
| --- | --- | --- | --- |
| [F1](#f1-combined-current-and-target-workbooks) | A workbook that holds both the Current and the Target Profile gets one warning about the other half | Mitigated | Optional input workbook to compare against (v1.4) |
| [F3](#f3-absence-statements-and-the-citation-check) | A cell that states an absence and adds another clause is a warning, not an error or a pass | Fixed in 1.2.0 | Keep; a clause joined by a comma alone is still read as part of the absence |
| [F5](#f5-note-a-is-read-differently-by-the-two-use-case-3-profiles) | The two Use Case 3 profiles read note (a) differently (now the same way) | Fixed in 1.2.0 | Both list every row that applies best practice |
| [F8](#f8-prompt-requirements-with-no-check) | Some prompt requirements have no check | Partly fixed in 1.2.0 | Three deterministic checks added; policy section granularity and the rest stay with the reviewer |
| [F10](#f10-a-colon-or-hyphen-is-accepted-after-a-prefix) | A colon or hyphen is accepted where the prompt shows an em dash | By design | Keep; possibly a strict option later |
| [F11](#f11-excluded-outcomes-and-other-template-differences) | Rows the template marks as excluded still need every Use Case column filled | Documented | Follow the prompt until NIST reconciles the two documents |
| [F12](#f12-column-q-holds-citations-not-informative-references) | NIST informative references in Column Q are treated as citations | Documented | Follow the prompt; informative-reference checks (v1.5) |
| [F14](#f14-outcomes-from-other-catalogs-are-errors) | Rows that are not CSF 2.0 outcomes are errors | Fixed in 1.3.0 for Privacy Framework outcomes | Privacy Framework 1.0 outcomes are checked against their own Core; other catalogs' rows are still errors |

## F1: Combined Current and Target workbooks

NIST's template keeps the Current Profile (columns E to K) and the Target Profile (columns L to Q)
on one sheet. Each use case expects the other half to stay untouched, and csf-verify cannot tell
content that was already there from content the AI added.

- **What happens now.** When more than 10 rows hold content in the other half, you get one
  sheet-level warning instead of one warning per cell (since 1.0.1). That warning has no cell, so
  the annotated workbook cannot mark it. With 10 rows or fewer, each cell is still reported.
- **What to do.** If the other half was in the workbook before the AI pass, read the warning as
  expected. If it was not, compare the output with the input workbook.
- **Plan (v1.4).** Accept the input workbook as an optional input and report only cells the AI
  changed.

## F3: Absence statements and the citation check

The Use Case 2 prompt says "An uncited assertion is a fabrication." A cell that only says the
sources are silent ("No documented policy exists.") makes no claim, so it needs no citation.

- **What happens now (since 1.2.0).** A cell that is one absence clause needs no citation. A cell
  that starts with an absence and goes on to another clause (after a semicolon, a full stop, a
  question or exclamation mark, a newline, "but", "although", "though", "whereas", "however", or
  ", and" not followed by "no", "none", "nor", "not" or "neither") and cites nothing is reported by
  `absence-with-claim` as a warning: "states an absence and another statement with no citation
  ID". So "No policy exists, and staff patch monthly." and "No policy exists; practice is
  unverified." are both warnings, and neither passes silently nor fails a pipeline.
- **What is left.** A clause joined by a comma alone, or by "and" with no comma ("No policy exists
  and staff patch monthly."), is read as part of the absence statement, so that lists such as "No
  policy, standard or procedure covers asset discovery and inventory." are not reported.
- **What to do.** Read the warnings; the second clause may be another absence.

## F5: Note (a) is read differently by the two Use Case 3 profiles

Both Use Case 3 prompts say the Assumptions note (a) lists outcomes where the sources defined no
target "and best practice was applied".

- **What happens now (since 1.2.0).** Both profiles expect every row that applies best practice,
  in any state. In the full profile a row applies best practice when column N says "Best practice
  applied:" (`assumptions-cover-best-practice`, which replaces `assumptions-cover-not-addressed`);
  the abbreviated prompt has no such label, so there a row that mentions "best practice" counts.
  A Not addressed row must carry the label anyway (`not-addressed-best-practice`).
- **What to do.** List in note (a) every row that applies best practice.

## F8: Prompt requirements with no check

csf-verify's checks are derived from the prompts. They do not cover every requirement.

| Requirement | Plan |
| --- | --- |
| Use Case 2, columns G and H: 1 to 2 sentences | Checked since 1.2.0 (`gh-sentence-limit`, warning) |
| Use Case 3, Column Q: citation keys separated by semicolons | Checked since 1.2.0 (`q-citation-separator`, warning) |
| Use Case 3: `Low` priority where no source speaks, unless Column S justifies it | Checked since 1.2.0 (`l-low-when-unsourced`, warning): a row whose column Q cites no requirement or risk register entry |
| Use Case 2: policy citations to section granularity (`POL-xx §n`) | Reviewer judgment: the three real Claude answers define one register key per section ("POL-36" for "§5 Roles and Responsibilities") or name the section in words, so requiring "§n" raised up to 30 findings on one answer, most of them false alarms |
| Use Case 2: do not infer a control from adjacent controls; state both when sources conflict | Reviewer judgment; candidate for the optional AI checks |
| Use Case 3: do not restate the requirement as the target; record rejected alternatives in Column S | Reviewer judgment; candidate for the optional AI checks |
| Use Case 3, Assumptions (d) and (e): content, not only headings | Reviewer judgment |
| Use Case 1: a citation for every evidentiary claim (checked per subsection today) | Reviewer judgment |


## Workbook edge cases

Two loader cases are not among the audit's numbered findings:

- **Formula cells without a cached value.** openpyxl reads the value a spreadsheet application
  last calculated. A workbook produced by a tool that wrote formulas and did not calculate them
  has no value to read, so csf-verify now rejects it with a clear error instead of reporting the
  cells as blank. Open and save the workbook in Excel/LibreOffice, or paste the values (P3).
- **A title row above the header.** The header row is now detected from the template's column
  names, so a title row above it is skipped instead of being read as the header (P4).

## F10: A colon or hyphen is accepted after a prefix

The prompts show `<Prefix> — <text>` with an em dash. csf-verify also accepts a colon, a hyphen or
an en dash, because AI tools and spreadsheets often replace the em dash. Text after the prefix is
still required (since 1.0.1). This is deliberate. A strict option may be added if users ask for it.

## F11: Excluded outcomes and other template differences

The prompts and NIST's template disagree in three places. csf-verify follows the prompts, because
they are what the AI was asked to do.

- **Excluded outcomes.** The template says a row with "Included in Profile?" set to no, or left
  blank, leaves every other field blank. The prompts say every row is filled ("No cell may be
  blank" in Use Case 2; columns C, D, L to Q "for all 134 outcomes" in Use Case 3). A workbook that
  follows the template gets one error per blank cell on those rows.
- **Target Priority.** The template accepts any scale; the Use Case 3 prompt asks for Mandatory,
  High, Medium or Low.
- **Target CSF Tier.** NIST's Tiers guide allows one overall Tier; the Use Case 3 prompt asks for a
  Tier on every Function and Category row.

**What to do.** If you followed the template on purpose, read these findings as expected.
**Plan.** Keep following the prompts, and revisit when NIST publishes SP 1353 as final.

## F12: Column Q holds citations, not informative references

The template calls Column Q "Target Selected Informative References". The Use Case 3 prompt puts
the AI's source citations there. A NIST informative reference in Column Q (such as `SP 800-53
AC-2`) is checked as a citation and reported when it matches no declared citation key.

**What to do.** Put NIST informative references in Notes. **Plan.** Follow the prompt; checks for
informative references are on the roadmap for v1.5.

## F14: Outcomes from other catalogs are errors

Community and organizational profiles may add outcomes that are not in the CSF 2.0 Core, such as
NIST Privacy Framework outcomes (`ID.IM-P1`) or an organization's own.

- **What happens now (since 1.3.0).** NIST Privacy Framework 1.0 outcomes, which the Genomic Data
  community profile selects, are checked against the bundled Privacy Framework 1.0 Core: the ID
  must exist and the text must match, as for CSF outcomes, and a community profile's Privacy
  Framework outcomes count in the coverage check. They are no longer CSF Core ID errors (see
  [community profiles](community-profiles.md#privacy-framework-outcomes)). Any other row that is
  not a CSF 2.0 outcome is still an error from the Core ID check (and, for an ID shaped like a
  CSF Subcategory such as `PR.AA-99`, from the Use Case 3 row check), so the run fails
  `--fail-on error`.
- **What to do.** Read the errors for an organization's own rows as expected for rows you added
  on purpose.
