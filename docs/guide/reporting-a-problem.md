# Reporting a problem

Found a finding that is wrong, a mistake csf-verify missed, or a check that stopped with an error?
Please tell us. **Your files never need to leave your computer to do it.** csf-verify can write a
small bug report that describes the shape of your files without any of their text, and you can
read every line of it before you share it.

## 1. Note the rule ID

Every finding names the rule behind it, such as `sp1353-ipd.uc2.citation-resolves`. You can see it
in the HTML report (in each finding's detail), in `report.md`, and in `findings.json`. To read what
a rule checks and the NIST text it comes from:

```bash
csf-verify rules explain sp1353-ipd.uc2.citation-resolves
```

For a mistake that was **missed**, note the rule you expected to catch it, if you know it (the
[rule reference](../rules/index.md) lists them all). First look under **Checks not run** in the
report: the check may have needed an input you didn't give.

## 2. Make the bug report

On the command line, run the same check again with `--report-bug`:

```bash
csf-verify check my-analysis.xlsx --use-case uc2 --sources my-sources/ --out my-report --report-bug
```

csf-verify writes `my-report/bug-report.json` next to the other reports. It does this even when the
check stops with an error, so a crash can be reported the same way.

On the [browser page](web.md), select **Download a bug report** under the status line after a
check has run, or after it has stopped with an error.

## 3. Read it before you share it

`bug-report.json` is a plain text file: open it in any text editor. It is built from an allowlist,
so a piece of text is kept only when it is csf-verify's own (a rule ID, a status word from NIST's
prompt, a CSF outcome ID) or is reduced to a count or a mask.

| What it contains | What it never contains |
| --- | --- |
| csf-verify, Python and operating system versions | Your file names or folder paths |
| The use case, prompt variant, profile and CSF Core versions | Your user name or computer name |
| Each input's role, file type and size | The text of any cell, paragraph or heading |
| Each finding's rule ID, severity, sheet and cell | Finding messages and evidence (they quote your text) |
| Outcome IDs, such as `GV.OC-01` | Your organization's name, or the names of your citation keys |
| Status words and prefixes from the prompt, such as `Partial —` | Sheet or heading names you chose (they become `<sheet 1>`, `<sheet 2>`) |
| Citations as masks: `POL-03 §4.2` becomes `AAA-99 §9.9` | Error messages (they can quote a file name) |
| Everything else as a count: `<text, 84 chars, 14 words>` | Anything sent anywhere: csf-verify never uploads it |

A row of a Use Case 2 analysis looks like this:

```json
{
  "cells": {
    "A": "GV.OC-01",
    "B": "<CSF Core text>",
    "G": "<text, 142 chars, 22 words> [<cite:policy AAA-AAA §9.9>].",
    "H": "Strength — <text, 110 chars, 19 words> [<cite:interview AAA-AAAA>]."
  },
  "outcome_id": "GV.OC-01",
  "row": 4,
  "sheet": "Current and Target Profile"
}
```

`<CSF Core text>` means the cell holds the official CSF 2.0 outcome text exactly. Masks keep only
the shape of a short value: letters become `A` or `a`, digits become `9`, punctuation stays.

If the check stopped with an error, the `error` block gives its type and a short code such as
`TableError at loaders/tabular.py:_read_xlsx`: where in csf-verify the problem surfaced. Put that
code in the issue title.

If you still see something you would rather not share, delete it from the file: the rest is still
useful. If your organization does not allow sharing even this, the rule ID, the cell and the
sentence in step 4 are often enough.

## 4. Write one made-up sentence

Describe the problem with a sentence you make up, in the same form as the real one, so we can
reproduce it. For example:

> Column H of GV.PO-01 says "Partial — Staff review the fictional policy each quarter [POL-01 §2]."
> and csf-verify reports `sp1353-ipd.uc2.citation-resolves`, but POL-01 is in the source register.

Use made-up names and facts only. Never paste text from your real documents, even edited.

## 5. Open an issue

Open a [bug report on GitHub](https://github.com/henriquebianco-hub/csf-verify/issues/new?template=bug-report.yml).
The form asks for:

- the rule ID (or the error code);
- whether it is a **false alarm** (a finding that should not be there), a **missed problem** (a
  mistake with no finding) or an **error** (the check stopped);
- your made-up sentence;
- `bug-report.json`, attached or pasted, after you have read it.

**A security problem** (for example a report that runs a script, or a file that makes csf-verify
reach the network) should not go in a public issue: follow the [security policy](../SECURITY.md).

## Why it works this way

csf-verify runs on your computer and sends nothing anywhere (see [Privacy](../PRIVACY.md)). The
bug report keeps that promise: making it involves no network, and it leaves your computer only if
you attach it to an issue yourself. A test plants made-up words in every cell, heading, sheet
name, file name and setting, and checks that none of them reaches the bug report; another checks
that every word in it comes from csf-verify itself.
