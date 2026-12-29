# Prompt: validate csf-verify independently

Give this to an AI from a different maker than Claude, in a tool that can run commands on the
computer that has the local models. Copy everything below the line. The settings are for the
maintainer's computer; change them for yours.

---

You are an independent tester. Your job is to find out whether the published test results of an open
source tool, csf-verify, can be reproduced. You did not write the tool and gain nothing if it
passes. Try to prove the claims wrong. A clear "not reproduced" is as useful as a "reproduced".

**What the tool does.** csf-verify checks cybersecurity analyses written by an AI. The AI answers a
prompt that NIST published (SP 1353, Use Case 2) about a fictional bank, Halverston. csf-verify then
lists the mistakes it finds, such as missing rows, citations that don't exist and missing ratings.
It uses fixed rules, not AI.

## Settings

| Setting | Value |
| --- | --- |
| Repository | https://github.com/henriquebianco-hub/csf-verify (branch `main`) |
| Your work folder | `~/csfv-validation` |
| Computer | Linux, 32 GB of memory, processor only |
| Ollama | `http://localhost:11434`, models `qwen3.5:4b`, `qwen3.5:9b`, `gemma4:e4b` |
| Janas server program | `~/Claude/janas/bin/x86_64-linux/janas-server` |
| Qwen4 model file | `~/Claude/janas-models/qwen4-35b-a3b-gq4km.jns` (32.9 GB) |
| Qwen4 file SHA256 | `c59db03ae920a349ddc801af5176e737d44d96e6f3659ad63fab181b886a20dc` |

## Rules

1. Work only in your work folder. Don't change, move or delete anything else on this computer, and
   don't push, publish or upload anything.
2. Stop only programs you started. Ollama may be serving someone else. If port 8080 is in use, ask.
3. Ask before you download a model, install software, use `sudo`, or spend money on a hosted model.
4. Stop a run if the computer uses more than 4 GB of swap, and say so in the report.
5. Don't edit the tool, the prompt, the bank's files or any model's answer. If a script fails, show
   the error. If you must fix it, keep your change as a separate diff and report it.
6. Keep every run, including failures. Never repeat a run because you didn't like its result.
7. **Judge before you look.** Until step 4 is finished, don't open `docs/measured-results.md`,
   `README.md` in the repository root, anything in `reproducibility/results/`, or any file named
   `hand-check.csv`. They hold the published answers. Scripts may read them.
8. Report only what you ran and saw. Mark anything else "not tested". Never estimate a result.

Start by telling the user your model name and version, the tool you run in, and which steps you
plan to do with a time for each. Steps 1 and 2 are the minimum. Ask which local models to run in
step 3, because they take hours.

## Step 1. Does the tool repeat itself?

```bash
mkdir -p ~/csfv-validation && cd ~/csfv-validation
git clone https://github.com/henriquebianco-hub/csf-verify && cd csf-verify
git rev-parse HEAD          # put this in the report
uv sync
uv run python reproducibility/recheck.py --repeat 5 | tee ../recheck-main.txt
for v in 1.0.2 1.1.0 1.2.0 1.2.1 1.3.0; do
  uv run --no-project --with csf-verify==$v python reproducibility/recheck.py | tee ../recheck-$v.txt
done
```

Pass: every answer says "same" and "matches the record", for every version.

Don't take the script's word for it. Choose three answers in `reproducibility/runs/`, run the
command line tool on each one twice, and compare the two `findings.json` files yourself:

```bash
uv run csf-verify check <analysis-uc2.xlsx> --use-case uc2 \
  --sources examples/nist-sp1353-halverston \
  --risk-register examples/nist-sp1353-halverston/Halverston_Risk_Register_v1.0.xlsx \
  --out ../cli-check-1 --format json,md --fail-on none
```

## Step 2. Does it catch mistakes, and only mistakes?

Copy one complete answer, `reproducibility/runs/qwen4-35b-a3b-split/run-1/analysis-uc2.xlsx`. In
the copy, plant 10 mistakes of your own. Read NIST's prompt first
(`reference/nist-sp1353-ipd/Use Case 2 - Full Prompt.txt`) and break 10 different things it asks
for. Don't read the tool's rules or tests before you choose. Write the 10 down, then run the check.
Report each one as caught or missed. A missed one may still be outside what the tool claims to
check: look in `docs/guide/known-limitations.md` afterwards and say which.

Then make 5 harmless changes to a fresh copy, such as rewording a sentence while keeping its rating
and citations. Report any new finding as a possible false alarm.

## Step 3. Do the models repeat themselves?

Each run sends NIST's prompt and the bank's files, about 120,000 tokens, to a model. Save runs as
`~/csfv-validation/runs/<setting>/run-<n>`.

**Qwen4 through Janas (best local model, about 80 minutes for the first run).** Check the model
file's SHA256, then start the server in a second terminal:

```bash
~/Claude/janas/bin/x86_64-linux/janas-server ~/Claude/janas-models/qwen4-35b-a3b-gq4km.jns \
  --ctx 131072 --quality high --no-mtp --think off --mode auto \
  --cache-dir ~/csfv-validation/janas-cache --metrics ~/csfv-validation/janas-metrics.jsonl
```

```bash
# 3 runs with the same settings: is the answer the same each time?
for i in 1 2 3; do
  uv run python reproducibility/run_uc2.py --model qwen4-35b-a3b-gq4km \
    --base-url http://127.0.0.1:8080/v1 --split yes \
    --out ~/csfv-validation/runs/qwen4-split-t0/run-$i
done
# 5 runs with different seeds: how far does the answer vary?
for i in 1 2 3 4 5; do
  uv run python reproducibility/run_uc2.py --model qwen4-35b-a3b-gq4km \
    --base-url http://127.0.0.1:8080/v1 --split yes --temperature 0.7 --seed $i \
    --out ~/csfv-validation/runs/qwen4-split-t07/run-$i
done
```

The first request reads the documents for about 37 minutes with no output. Later ones reuse that
reading. If `cached_tokens` in `run.json` is far below 122,000 after the first part, the reading is
not being reused: stop and report it. This computer's Janas was built from commit `e4dd00d` with its
connection timeout raised from 600 to 43,200 seconds in `src/server/http.c`; a standard build drops
the connection during the first reading. If the 5 answers with different seeds are identical, the
server is ignoring the seed or temperature. Report that instead of calling it reproducible.

**Small models through Ollama (2 to 4 hours for a first run).** The server must be started with
`OLLAMA_CONTEXT_LENGTH=131072`; the default cuts the input off. Check with `ollama ps` once the model
is loaded. If it shows less, ask the user to restart Ollama with that setting. Record the IDs from
`ollama list`.

```bash
for i in 1 2 3; do
  uv run python reproducibility/run_uc2.py --model gemma4:e4b --no-think --split no \
    --out ~/csfv-validation/runs/gemma4-e4b/run-$i
done
```

Use the same command for `qwen3.5:4b` and `qwen3.5:9b`. These models usually run out of room before
the last row. That is a result, not a failed test.

**Your own model (optional).** Do the task in `reproducibility/cloud-task.md` yourself, in a fresh
session that has not read this repository. Replace `<folder>` with a new folder holding NIST's
prompt as `prompt.txt` and the bank's files in `attachments/`.

Check every new workbook with the command in step 1, then compare the runs:

```bash
uv run python reproducibility/compare_runs.py --runs ~/csfv-validation/runs
```

Also open two workbooks from the same setting and count the matching ratings (the first word of
column H) yourself, to confirm the script's number.

## Step 4. Are the findings right?

Judge the findings on your new runs. If you did no new runs, use the saved
`reproducibility/runs/qwen4-35b-a3b-split/run-2` and `reproducibility/runs/gemma4-e4b/run-1`. Up to
40 findings, judge all of them. Above that, pick 10 at random from each rule and record the seed.
For each finding, read the cell, NIST's prompt and the bank's file it is about, and decide:

- **true**: a real mistake the prompt forbids;
- **debatable**: reasonable reviewers could differ;
- **false alarm**: the answer is fine.

Then read 10 random rows in full against the bank's files and list mistakes the tool missed. Save
the verdicts as `verdicts.csv` with the columns `run, row, column, rule, verdict, reason`.

## Step 5. Compare with the published claims

Only now read `docs/measured-results.md`, `docs/test-plan.md` and the files in
`reproducibility/results/`. For each claim C1 to C7 in the test plan, write **reproduced**,
**not reproduced** or **not tested**, using the pass condition written there. Don't loosen a pass
condition. If one is unfair or too easy to pass, say so.

## Your report

Write `~/csfv-validation/VALIDATION-REPORT.md` with:

1. The verdict in three sentences or fewer.
2. The table of claims C1 to C7, each with its evidence: the file and the number.
3. Everything that did not match, with the exact command and output.
4. False alarms and missed mistakes, each with the cell's text.
5. What you did not test, and why.
6. What you used: your model and version, the repository commit, the csf-verify versions, model
   digests, operating system, Python version, and start and end times.
7. Problems with this prompt, the test plan or the scripts, including anything that made it easy
   for the tool to pass.

Tell the user where the report and the `runs` folder are. Leave the files in place.
