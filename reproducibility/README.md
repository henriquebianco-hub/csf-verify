# Check our results yourself

Everything behind the [measured results](../docs/measured-results.md): the answers the AI models
wrote, the findings csf-verify gave on them, and the scripts to repeat both. The
[test plan](../docs/test-plan.md) says what is tested and what would count as a failure.

## Re-check the saved answers (no AI, about a minute)

```bash
git clone https://github.com/henriquebianco-hub/csf-verify && cd csf-verify
uv sync
uv run python reproducibility/recheck.py
```

It checks each saved answer three times, with the source files in a different order each time, and
compares the findings with `results/findings-by-version.json`. "All answers give the recorded
findings" means you got exactly our results. To test a release as published on PyPI:

```bash
uv run --no-project --with csf-verify==1.3.0 python reproducibility/recheck.py
```

## What is here

| Path | What it holds |
| --- | --- |
| `runs/<setting>/run-<n>/` | One AI answer: `answer.md` as the model wrote it, `analysis-uc2.xlsx` converted for csf-verify, `run.json` with the model, time and tokens |
| `results/findings-by-version.json` | Findings per answer and release: count, rules, and a SHA256 of the full findings |
| `results/runs.csv`, `results/pairs.csv` | Rows, ratings and findings per run, and how far repeat runs agree |
| `recheck.py` | Checks the saved answers and compares them with the record |
| `compare_runs.py` | Compares repeat runs of the same setting |
| `run_uc2.py` | Sends NIST's prompt to a local or hosted model and saves the answer |
| `cloud_cycle.sh`, `cloud-task.md` | Repeats the Claude runs with Claude Code |
| `INDEPENDENT-VALIDATION.md` | A prompt for another AI to run the tests itself and try to prove us wrong |

The three first Claude answers and their hand check are in
[`tests/fixtures/real-model-output/`](../tests/fixtures/real-model-output/README.md). The scripts
read them from there.

## Repeat the model runs

New runs go in a folder outside the repository. Your answers will differ from ours; the question is
whether they support the same claims.

```bash
# A local model in Ollama, started with OLLAMA_CONTEXT_LENGTH=131072
uv run python reproducibility/run_uc2.py --model gemma4:e4b --no-think --split no \
  --out ~/csfv-runs/gemma4-e4b/run-2

# A local model on a llama.cpp-style server, split by CSF Function, with a seed
uv run python reproducibility/run_uc2.py --model qwen4-35b-a3b-gq4km \
  --base-url http://127.0.0.1:8080/v1 --split yes --temperature 0.7 --seed 1 \
  --out ~/csfv-runs/qwen4-35b-a3b-split-t07/run-1

# Claude, five fresh sessions
reproducibility/cloud_cycle.sh claude-sonnet-5-5 5 ~/csfv-runs

# Compare them
uv run python reproducibility/compare_runs.py --runs ~/csfv-runs
```

Splitting by CSF Function is a workaround, not NIST's method. NIST gives one prompt for the whole
answer, and split runs are labelled in every report.

## About the saved local answers

They were written on December 16 to 18, 2026, on a 32 GB desktop (AMD Ryzen 7 5700G, no graphics
card), at temperature 0 with a 131,072-token context. The Ollama models ran on Ollama 0.40.22.
Qwen4 ran on Janas 0.13.0, from the file `qwen4-35b-a3b-gq4km.jns` (SHA256
`c59db03ae920a349ddc801af5176e737d44d96e6f3659ad63fab181b886a20dc`). `qwen3.5-4b-think` ran with
thinking on, the others with it off.

These early runs did not record the Ollama model digests or a seed, and the two Qwen4 split runs
used different versions of the runner. `run_uc2.py` now records the model digest, settings and a
SHA256 of the prompt.

The answers are AI-generated text about a fictional bank. The Halverston content they quote is
NIST's (https://csrc.nist.gov/pubs/sp/1353/ipd).
