# Check CSF identifiers in any file

csf-verify's full checks need an analysis made with one of NIST SP 1353's three use-case prompts.
Much CSF work doesn't look like that: a gap analysis, an implementation plan, a vendor's own
template, or an answer from an AI assistant that maps controls to CSF outcomes. For those files,
csf-verify can check one thing: **is every CSF outcome identifier in the file real in CSF 2.0?**

```bash
csf-verify check gap-analysis.md --use-case ids
```

It reads `.xlsx`, `.csv`, `.docx`, `.md`, `.txt` and `.json` files and reports:

- **Identifiers that don't exist**, such as `GV.XX-01` or `PR.DS-99`.
- **CSF 1.1 identifiers**, with where NIST moved them in CSF 2.0. `PR.AC-1`, for example, is
  reported as withdrawn and incorporated into `PR.AA-01` and `PR.AA-05`.
- **Privacy Framework identifiers that don't exist.** NIST Privacy Framework 1.0 identifiers,
  such as `ID.IM-P1` or `CT.DM-P3`, are checked against the Privacy Framework 1.0 Core (since
  1.3): `ID.IM-P1` passes, `PR.DS-P9` is reported.

Each finding names the cell (spreadsheets), the line (text files) or the paragraph (Word) where
the identifier was written, and the section heading above it when there is one.

## What it does not check

Only the identifiers. It does not read ratings, citations, outcome text or anything the file
claims, and it runs none of the SP 1353 prompt checks, because the file did not come from an
SP 1353 prompt. A clean result means every identifier it found is in the CSF 2.0 Core, nothing
more. If the file has no identifier at all, the report says that nothing was checked.

It finds identifiers written as a Function and Category code, with or without a Subcategory
number: `PR.AA`, `PR.AA-01`, `PR.AC-1`. A Function code on its own (`GV`) is not looked for,
because as a word it is too common. The pattern is in the `csf-ids.any` profile
([rule reference](../rules/csf-ids.any.md)).

Other inputs (`--sources`, `--register`, `--records` and so on) don't apply in this mode, and
csf-verify says so if you pass them.

## In the browser page

In step 1, pick the fourth card, **CSF identifiers only**, then add the file to check in step 2.
The page hides the other inputs, because this mode doesn't use them.
