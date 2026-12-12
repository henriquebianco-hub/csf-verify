# Known limitations

An independent audit of v1.0.0 (December 2026) reported 14 findings. Releases 1.0.1 and 1.0.2 fixed
five of them: a bare Column H rating (F2), citation checks that were skipped without saying so
(F6), the label on the system-of-record checks (F7), documentation errors (F9), and outcome IDs
from other catalogs read as CSF IDs (F13). This page lists what is still open. For each item it says what happens, what to do
about it when you review a report, and what is planned.

Each item keeps the audit's number (F1 to F14), so you can match it to the audit report.

## Summary

| # | What happens | Status | Plan |
| --- | --- | --- | --- |
| [F1](#f1-combined-current-and-target-workbooks) | A workbook that holds both the Current and the Target Profile gets one warning about the other half | Mitigated | Optional input workbook to compare against (v1.3) |
| [F3](#f3-absence-statements-and-the-citation-check) | Some uncited claims after "No ..." pass; some two-part absence statements are flagged | Partly fixed | Report mixed cells as warnings instead of passing them (v1.1) |
| [F4](#f4-the-use-case-3-state-is-matched-anywhere-in-column-n) | Use Case 3 finds "addressed" or "not addressed" anywhere in Column N, not only as the row's state | Open | Read the state from the start of Column N, once, for all three rules (v1.1) |
| [F5](#f5-note-a-is-read-differently-by-the-two-use-case-3-profiles) | The full and abbreviated Use Case 3 profiles read note (a) differently | Open | Use one reading in both profiles (v1.1) |
| [F8](#f8-prompt-requirements-with-no-check) | Some prompt requirements have no check | Open | Add the deterministic ones (v1.1); the rest stay with the reviewer |
| [F10](#f10-a-colon-or-hyphen-is-accepted-after-a-prefix) | A colon or hyphen is accepted where the prompt shows an em dash | By design | Keep; possibly a strict option later |
| [F11](#f11-excluded-outcomes-and-other-template-differences) | Rows the template marks as excluded still need every Use Case column filled | Documented | Follow the prompt until NIST reconciles the two documents |
| [F12](#f12-column-q-holds-citations-not-informative-references) | NIST informative references in Column Q are treated as citations | Documented | Follow the prompt; informative-reference checks (v1.4) |
| [F14](#f14-outcomes-from-other-catalogs-are-errors) | Rows that are not CSF 2.0 outcomes are errors | Documented | Privacy Framework outcomes (v1.2) |

## F1: Combined Current and Target workbooks

NIST's template keeps the Current Profile (columns E to K) and the Target Profile (columns L to Q)
on one sheet. Each use case expects the other half to stay untouched, and csf-verify cannot tell
content that was already there from content the AI added.

- **What happens now.** When more than 10 rows hold content in the other half, you get one
  sheet-level warning instead of one warning per cell (since 1.0.1). That warning has no cell, so
  the annotated workbook cannot mark it. With 10 rows or fewer, each cell is still reported.
- **What to do.** If the other half was in the workbook before the AI pass, read the warning as
  expected. If it was not, compare the output with the input workbook.
- **Plan (v1.3).** Accept the input workbook as an optional input and report only cells the AI
  changed.

## F3: Absence statements and the citation check

The Use Case 2 prompt says "An uncited assertion is a fabrication." A cell that only says the
sources are silent ("No documented policy exists.") makes no claim, so it needs no citation.

- **What happens now.** The exemption stops at a semicolon, a full stop, a question or exclamation
  mark, or "but". It does not stop at "and" or a comma. So "No policy exists, and staff patch
  monthly." passes without a citation, and "No policy exists; practice is unverified." is
  flagged.
- **What to do.** Read cells that start with "No", "None" or "The sources are silent" in full.
- **Plan (v1.1).** Exempt only a cell that is one absence clause. Report a cell that adds another
  clause as a warning ("states an absence and another statement without a citation"), so neither
  case passes silently and neither fails a pipeline.

## F4: The Use Case 3 state is matched anywhere in Column N

The prompt asks for one state per row in Column N: Addressed, Partially addressed or Not addressed.

- **What happens now.** Three rules look for the words anywhere in the cell. "Implement controls
  so that identified gaps are addressed." passes, though it states no state. "Document why some
  risks are not addressed by the current policy." gets three errors, though it is a valid target.
- **What to do.** Check that each Column N cell opens with its state.
- **Plan (v1.1).** Read the state once, from the start of Column N, and share it between the state
  check, the "Best practice applied:" check and the Assumptions cross-check.

## F5: Note (a) is read differently by the two Use Case 3 profiles

Both Use Case 3 prompts say the Assumptions note (a) lists outcomes where the sources defined no
target "and best practice was applied".

- **What happens now.** The full profile expects every Not addressed row in note (a). The
  abbreviated profile expects every row that applies best practice, whatever its state. A
  Partially addressed row that applies best practice is reported by one profile and not the other.
- **What to do.** List in note (a) every Not addressed row and every row that applies best
  practice. That satisfies both profiles.
- **Plan (v1.1).** Use one reading in both profiles: a row belongs in note (a) when Column N says
  "Best practice applied:", in any state. The Use Case 3 example will be updated to match.

## F8: Prompt requirements with no check

csf-verify's checks are derived from the prompts. They do not cover every requirement.

| Requirement | Plan |
| --- | --- |
| Use Case 2, columns G and H: 1 to 2 sentences | Add a sentence-count check (v1.1) |
| Use Case 3, Column Q: citation keys separated by semicolons | Add a separator check (v1.1) |
| Use Case 3: `Low` priority where no source speaks, unless Column S justifies it | Add a check (v1.1) |
| Use Case 2: policy citations to section granularity (`POL-xx §n`) | Make the section required in the citation pattern (v1.1) |
| Use Case 2: do not infer a control from adjacent controls; state both when sources conflict | Reviewer judgment; candidate for the optional AI checks |
| Use Case 3: do not restate the requirement as the target; record rejected alternatives in Column S | Reviewer judgment; candidate for the optional AI checks |
| Use Case 3, Assumptions (d) and (e): content, not only headings | Reviewer judgment |
| Use Case 1: a citation for every evidentiary claim (checked per subsection today) | Reviewer judgment |


## Workbook edge cases

Two loader cases are not among the audit's numbered findings:

- **Formula cells without a cached value.** openpyxl reads the value a spreadsheet application
  last calculated. A workbook produced by a tool that wrote formulas and did not calculate them
  reads those cells as blank, so they are reported as blank. Paste the values, or open and save
  the workbook in Excel/LibreOffice, before checking it (P3).
- **A title row above the header.** The template's header must be row 1. A title row is read as
  the header and the real header row as data, which adds a spurious Core-ID finding (P4). Delete
  the title row.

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
informative references are on the roadmap for v1.4.

## F14: Outcomes from other catalogs are errors

Community and organizational profiles may add outcomes that are not in the CSF 2.0 Core, such as
NIST Privacy Framework outcomes (`ID.IM-P1`) or an organization's own. Each such row is reported as
an error by the Core ID check, and in Use Case 3 by the row check, so the run fails
`--fail-on error`.

**What to do.** Read those errors as expected for rows you added on purpose. **Plan.** NIST
Privacy Framework outcomes are on the roadmap for v1.2 (see
[community profiles](community-profiles.md)).
