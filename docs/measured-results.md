# Measured results on real AI output

csf-verify is tested on real AI answers, not only on examples with planted mistakes. This page
records every measured run so far: what each model was given, what csf-verify reported, and
how each finding was judged. Claude judged the findings first, and one person, the maintainer,
confirmed each one. The runs are small (one fictional bank, one use case, one run per setting), so
read the numbers as a first measurement, not a benchmark.

## How the runs were made

- **Prompt:** NIST SP 1353 initial public draft, `Use Case 2 - Full Prompt.txt`
  ([`reference/nist-sp1353-ipd/`](https://github.com/henriquebianco-hub/csf-verify/tree/main/reference/nist-sp1353-ipd)),
  unmodified. Only its placeholders were filled: organization, assessment date (29 July 2026)
  and `.xlsx` output. One run, marked below, split the prompt by CSF Function.
- **Inputs:** NIST's fictional Halverston Community Bank files, unmodified: the policy handbook,
  the core banking security requirements, the interview notes, the risk register and the
  Organizational Profile template
  ([`examples/nist-sp1353-halverston/`](https://github.com/henriquebianco-hub/csf-verify/tree/main/examples/nist-sp1353-halverston)).
- **Check:** csf-verify with the handbook, requirements and interview notes as `--sources` and
  NIST's risk register. Two checks cannot run on Halverston, because it has no inventory and no
  register of source files: `records-agree` and `register-matches-sources`.
- **Hand check:** Claude judged every finding against the Halverston files, and the maintainer
  then confirmed each verdict. A finding is **true** (a real error the prompt forbids),
  **debatable** (worth a reviewer's look; reasonable people could differ) or **false alarm**.

## Cloud models: Claude (December 16, 2026)

Each model started fresh in its own folder, with no web access and no way to see csf-verify or
its rules. The workbooks are in
[`tests/fixtures/real-model-output/`](https://github.com/henriquebianco-hub/csf-verify/blob/main/tests/fixtures/real-model-output/README.md),
and every finding's verdict and reason is in
[`hand-check.csv`](https://github.com/henriquebianco-hub/csf-verify/blob/main/tests/fixtures/real-model-output/hand-check.csv).

| Model | Ratings (Strength / Partial / Gap / Undetermined) | Findings, csf-verify 1.0.2 | Findings, csf-verify 1.1.0 | Hand check |
| --- | --- | --- | --- | --- |
| Claude Opus 5.5 | 18 / 81 / 2 / 5 | 16 | 1 | The 1 that remains is debatable; the other 15 were false alarms |
| Claude Sonnet 5.5 | 11 / 86 / 1 / 8 | 7 | 0 | All 7 were false alarms |
| Claude Haiku 5.5 | 12 / 88 / 3 / 3 | 8 | 0 | All 8 were false alarms |

- **False alarms.** csf-verify 1.0.2 raised 31 findings on the three answers: 30 false alarms and
  one debatable. They came from three rules: advice words that also appear in policy text,
  risk register entries cited as evidence for outcomes about recording risks, and absence
  statements the citation check did not recognize. All three were fixed, and 1.1.0 raises only
  the debatable one: Opus rates GV.SC-03 Strength citing a register entry that is still In
  Progress.
- **Misses.** The hand check found 3 points csf-verify does not flag: Haiku rated Category and
  Function rows, which the prompt does not ask for (minor), and two debatable Strength ratings.
  Those are judgment calls for the reviewer.
- **Mistakes caught.** 16 kinds of mistake the prompt forbids, planted into each real answer
  (48 in all), are all caught. A test runs this on every change.

These models made no real errors that csf-verify could catch. On strong models, its value is
confirming the answer's own self-checks independently (106 rows, no blanks, every citation
resolves) and listing what it could not check.

## Local models: Qwen and Gemma (December 17 and 18, 2026)

Same prompt and inputs, through Ollama on a 32 GB desktop, CPU only, at temperature 0 with a
131,072-token context. csf-verify was at commit `189061e` (the false alarm fixes above, before
the other 1.1.0 changes).

| Model | Time | Rows (of 106) | Findings | True | Debatable | False alarms |
| --- | --- | --- | --- | --- | --- | --- |
| qwen3.5:4b, thinking on | 3 h 16 min | 106 | 108 | 108 | 0 | 0 |
| qwen3.5:4b, thinking off | 3 h 12 min | 105 (one row skipped) | 106 | 106 | 0 | 0 |
| gemma4:e4b, thinking off | 1 h 47 min | 87 (cut off) | 25 | 25 | 0 | 0 |
| qwen3.5:9b, thinking off | 3 h 52 min | 84 (cut off) | 56 | 54 | 2 | 0 |

**All 295 findings were real errors, except 2 debatable ones. None was a false alarm.** These
are the first errors csf-verify caught in real AI output that nobody planted.

What it caught:

- **No rating scale.** qwen3.5:4b left out Strength / Partial / Gap / Undetermined in every row.
  With thinking on it wrote nothing in their place; with thinking off it used its own "[E]" and
  "[U]" tags.
- **A false self-check.** qwen3.5:4b's own Verification section says every citation resolves to
  its source register. Two rows cite RR-03, which is not in its register.
- **Citations to keys that don't exist.** qwen3.5:9b cites POL-RM, POL-Procurement, RR-PORTFOLIO
  and POL-PS on 31 rows; none is in its own register.
- **Open risks used as proof of a control** (the 2 debatable findings). qwen3.5:9b rates GV.RM-04
  and GV.SC-03 Strength citing risks that are In Progress and Open.
- **Silent truncation.** Three of the four answers ran out of context and stopped mid-table.
  csf-verify listed every missing row and every Undetermined row left out of the assumptions
  table. qwen3.5:4b with thinking off also skipped RS.MI-02 in the middle of the table, which is
  easy to miss by eye.

What it missed at that commit:

- **Copied section numbers.** Every small local model cited handbook sections such as "POL-IS §2"
  or "Section 131". The handbook's headings are not numbered; the models copied the locator style
  of the prompt's own worked example (`[POL-IS §2.1; POL-GOV §4]`). csf-verify 1.1.0 adds
  `sp1353-ipd.uc2.cited-section-exists`, which catches this; these four runs have not been
  re-checked with it yet.
- **Ratings that contradict their own text**, such as "Strength — … linkage to daily operations
  is informal". That is a judgment for the reviewer.
- gemma4:e4b copied the prompt's legend line into five column H cells; only its absence from the
  assumptions table was flagged.

**Practical limit.** NIST's prompt plus the Halverston files come to 117,000 to 123,000 tokens in
these models' tokenizers, which leaves too little room for a full answer in a 131,072-token
context.

## Qwen4-35B-A3B (December 18, 2026)

Run on the same 32 GB desktop through Janas-LLM, which streams the model's experts from disk,
with stock settings (no experts skipped, thinking off, Janas's default reduced-precision cache).

**Single prompt, as published.** 53 minutes, the best local answer so far, but still cut off by
the context at RS.CO-02, after 95 of 106 rows. csf-verify raised 24 findings: 19 true, all caused
by the cut-off (11 missing rows, 7 Undetermined rows never added to the assumptions table and 1
blank cell), and 5 false alarms. The false alarms came from the model's register defining bare
keys such as "SPEC" and "RR"; csf-verify 1.1.0 counts a key the answer's own register defines as
a citation and gives one `citation-scheme` warning instead. Every policy control, policy heading
and specification section it cited exists in the sources. One miss: it cites a requirement ID for
the specification that the specification does not contain, and no rule checks requirement IDs
against the specification yet.

**Prompt split by CSF Function (a variant, not NIST's method).** SP 1353 gives one prompt for the
whole answer. To fit a small context, a runner sent the same prompt and attachments six times,
once per Function (GV, ID, PR, DE, RS, RC), each with a one-line scope note, and merged the
answers. csf-verify 1.1.0 labels such a run as a variant in every output
([inputs](guide/inputs.md#made-with-the-prompt-split-by-csf-function)).

- All 106 rows came back in 80 minutes, with nothing cut off. After 37 minutes reading the
  documents, each Function took 4 to 12 minutes.
- csf-verify raised 34 findings: 32 true and 2 false alarms (the bare "RR" key, fixed in 1.1.0).
  26 of the true findings come from one slip: in PROTECT the model wrote "H: Partial — …" inside
  the cells, copying the label from the prompt's example. The other 6 are cells 1 to 5 words over
  the 40-word limit.
- A second split run with an improved runner gave 59 findings, mostly cells over the word limit.
  GOVERN came out identical in both runs, so the difference looks like the model's normal
  variation. That run was not judged finding by finding.

A capable local model on a desktop can complete Use Case 2 when the task is split, and csf-verify
then reduces the review to a short list of concrete items.

## Re-check on every release (December 29, 2026)

The runs above were each checked with the csf-verify version of their day. All ten saved answers
have now been checked again, three times each, with every release from 1.0.2 to 1.3.1. No model ran
again: this measures csf-verify, not the models. Counts are findings per answer.

| Answer | 1.0.2 | 1.1.0 | 1.2.0 to 1.3.1 |
| --- | --- | --- | --- |
| Claude Opus 5.5 | 16 | 1 | 1 |
| Claude Sonnet 5.5 | 7 | 0 | 0 |
| Claude Haiku 5.5 | 8 | 0 | 0 |
| qwen3.5:4b, thinking on | 112 | 206 | 206 |
| qwen3.5:4b, thinking off | 117 | 106 | 107 |
| gemma4:e4b | 32 | 103 | 103 |
| qwen3.5:9b | 65 | 105 | 105 |
| Qwen4-35B-A3B, single prompt | 29 | 22 | 23 |
| Qwen4-35B-A3B, split, run 1 | 43 | 33 | 54 |
| Qwen4-35B-A3B, split, run 2 | 70 | 59 | 93 |

- **Same answer, same findings.** Every repeat gave identical findings, whatever the order of the
  source files. Versions 1.2.0, 1.2.1, 1.3.0 and 1.3.1 give identical findings on all ten answers.
  Version 1.3.1 also gave them on Python 3.11, 3.12, 3.13 and 3.14.
- **The published Claude counts hold.** 16, 7 and 8 findings on 1.0.2, and 1, 0 and 0 on 1.1.0,
  come out again.
- **Why counts rise after 1.0.2.** 1.1.0 added the check for section numbers that don't exist
  (`cited-section-exists`): 98 more findings on qwen3.5:4b with thinking on, 76 on gemma4:e4b and
  47 on qwen3.5:9b. 1.2.0 added the two-sentence limit, which explains the Qwen4 split runs. These
  added findings have not been hand checked yet.
- **Planted mistakes.** The 16 kinds of mistake were also planted in the three complete local
  answers. All 46 that could be tested were caught; in the other 2 the model had already made that
  mistake in that row.
- **A miss this turned up.** qwen3.5:4b with thinking off cites "POL-IS §2" or "§5" of the Policy
  Handbook on 105 rows. The Handbook's sections are not numbered, but csf-verify accepts the
  citation because numbered list items in the Handbook start with "2." and "5.".

**Two runs of the same model.** The two Qwen4 split runs give 98 of 106 rows the same rating
(Cohen's kappa 0.84). GOVERN, 31 of those rows, came out word for word the same; in the other 75
rows, 67 ratings match. Only 15 of the 132 findings either run has are in both; two thirds are
sentence and word limits, which depend on the exact text. So far, the ratings repeat and the list of findings
does not. The runs used slightly different scripts, and one pair is too few to generalize from.

The answers, scripts and recorded findings are in
[`reproducibility/`](https://github.com/henriquebianco-hub/csf-verify/blob/main/reproducibility/README.md).
The [test plan](test-plan.md) says what will be run next, and how it will be judged.

## What these numbers don't show

- Claude judged the findings first and one person, the maintainer, confirmed each one, on one
  fictional bank, for one use case. Each setting ran once (twice for the Qwen4 split).
- The hand-check verdicts on the local runs cover the findings of csf-verify before 1.1.0. The
  findings later versions add have not been judged.
- A local run's wall-clock time depends on the machine; these are one CPU-only desktop's times.
- More models, the other two use cases, repeat runs and a second human reviewer are planned.

Anyone can repeat the test: the prompt and the bank's files are in the repository, unmodified.
