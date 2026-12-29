# Test plan: are the results reproducible?

The [measured results](measured-results.md) come from few runs: each model answered once, and one
local setting twice. One run can't show whether a result is typical. This plan says what will be
repeated, how many times, and what would count against csf-verify. It was written before the new
runs, so the pass conditions can't be fitted to the results.

## Two questions, tested separately

1. **Does csf-verify repeat itself?** The same answer, checked again, must give the same findings.
   This needs no AI and can be proved exactly.
2. **Do the models repeat themselves?** The same prompt gives a different answer each time. This
   can only be measured over several runs.

## Claims and pass conditions

| | Claim | Holds if | Status |
| --- | --- | --- | --- |
| C1 | The same answer gives the same findings | Every repeat is identical, on every tested system. One difference fails it. | Holds on Linux with Python 3.11 to 3.14; CI adds Windows and macOS |
| C2 | Results are stable between releases | Findings differ between two releases only where the changelog names a rule change | Holds for 1.2.0 to 1.3.1 (identical); 1.0.2 to 1.2.0 changed as the changelog says |
| C3 | Planted mistakes are caught | All 16 kinds are caught in every complete answer | Holds on 6 answers |
| C4 | False alarms are rare | At most 5% of judged findings are false alarms, and no single answer has more than 2 | Not tested on repeat runs |
| C5 | Strong cloud models make few errors csf-verify can catch | At least 4 of 5 runs of each Claude model have all 106 rows and no true error | One run each |
| C6 | Small local models make real errors | Every run has at least one true finding | One run each |
| C7 | A capable local model completes the task when it is split | At least 4 of 5 Qwen4 split runs have all 106 rows | 2 of 2 |

Two things are measured with no pass mark, because nobody has set one: how often repeat runs give a
row the same rating (with Cohen's kappa), and how many findings repeat runs share.

**What five runs can show.** If 5 of 5 runs succeed, the true failure rate could still be as high
as 45% (95% confidence). With 15 of 15 it could be 18%. So results will be written as "5 of 5
runs", never as "always".

## The runs

| Stage | What | Runs | Rough cost |
| --- | --- | --- | --- |
| 1 | Check the saved answers on every release, no AI | 10 answers, 6 releases, 3 repeats | About a minute per release. **Done** |
| 2 | Claude Opus 5.5, Sonnet 5.5 and Haiku 5.5 | 5 new runs each, 15 in all | Claude usage; the run files record it |
| 3 | Qwen4-35B-A3B, prompt split by CSF Function | 3 at temperature 0, then 5 at temperature 0.7 with seeds 1 to 5 | About 7 hours on the 32 GB desktop if the documents are read once and reused, 40 to 45 minutes per run after that |
| 4 | qwen3.5:4b, qwen3.5:9b and gemma4:e4b, thinking off | 3 each at temperature 0 | Up to 27 hours on the same desktop |
| 5 | The same stages, run by a different AI | See the [prompt](https://github.com/henriquebianco-hub/csf-verify/blob/main/reproducibility/INDEPENDENT-VALIDATION.md) | Depends on the stages chosen |
| 6 | Use Cases 1 and 3 | To be planned; they need a runner of their own | |

Temperature 0 asks whether the same settings give the same answer. Temperature 0.7 asks how far a
typical answer varies. The two are reported separately.

### Kept the same in every run

- NIST's prompt and the Halverston files, unmodified, from this repository.
- The exact model: the full model name for Claude, the file's SHA256 for Qwen4, and the digest
  Ollama reports for the others. If a digest differs from an earlier run, it is a new setting.
- One csf-verify release for all stages. The version is recorded with the findings.
- A fresh session for each run. The model can't see earlier answers, csf-verify or its rules.

The first Claude runs were made by agents inside another Claude session. The new ones use Claude
Code from the command line with the same task text, so they are reported as a separate setting.

### Every run counts

A run that is cut off, crashes or gives no workbook is kept and reported. No run is replaced
because of its result. A run stopped by something outside the model, such as a power cut, is
repeated, and the report says so.

## Judging the findings

1. An AI judges each finding against the Halverston files: **true**, **debatable** or
   **false alarm**, with a reason.
2. A second AI from a different maker does the same without seeing the first verdicts.
3. The maintainer decides every disagreement, and checks 20% of the findings the two agree on.

Answers with more than 40 findings are sampled: 10 findings from each rule, picked with a recorded
random seed, or all of them if the rule has fewer. The report gives how often the two judges agree.
For answers with few findings, the judge also reads 10 random rows in full to look for mistakes
csf-verify missed.

## Known weak points

- One fictional bank and one use case. Nothing here shows how csf-verify does on real documents.
- Claude helped write csf-verify, wrote three of the answers and judged them first. Stage 5 and the
  second judge are there for that reason.
- The people running the plan know what the project hopes to find. The recorded pass conditions
  and the rule that every run counts limit that, but don't remove it.
- Hosted models change. A hosted run can't be repeated exactly once the maker retires the model.

## Publishing

Every answer, run file, findings count and verdict goes in
[`reproducibility/`](https://github.com/henriquebianco-hub/csf-verify/blob/main/reproducibility/README.md),
including those that count against a claim. The measured results page gets one table per stage.
