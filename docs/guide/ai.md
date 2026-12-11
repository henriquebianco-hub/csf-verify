# Optional AI-assisted checks

Every check in csf-verify works without AI. The AI-assisted checks are an optional extra that
answers one question the deterministic checks can't: **does the passage a citation points to
actually say what the analysis claims?** A citation can exist, resolve to a real section and still
be used for a claim the section doesn't make, such as "patches within 7 days" citing a procedure
that says 30.

They are **off by default** and run only when you add `--ai`.

## What you get

For each citation that points to a specific passage (a section, a numbered paragraph, an interview
heading or a risk register row), csf-verify finds that passage in your source documents and asks a
model whether it supports the claim. The answer is one of *supports*, *supports only part*, *does
not support* or *unclear*.

- *Does not support* becomes a **warning**, and *supports only part* becomes an **info** finding.
- Every AI finding is labelled **AI-assisted, advisory** in every report, in its own layer
  (`ai-advisory`), and quotes the passage that was sent and the model's one-sentence reason, so you
  can check it yourself.
- AI findings never change or remove a deterministic finding, and **never decide the exit status**
  (`--fail-on`), so a CI pipeline does not depend on a model's opinion.
- The run table records the model, the prompt version and how many questions were asked.

Citations to a whole document (no section) are not checked: there is no passage to compare.

## With a local model (nothing leaves your computer)

[Ollama](https://ollama.com) runs small open models on an ordinary computer, without a GPU. Install
it, download a model, and point csf-verify at it:

```bash
ollama pull qwen3.5:4b
csf-verify check analysis.xlsx --sources sources/ --register register.csv \
  --ai --ai-model qwen3.5:4b
```

Ollama listens on `http://localhost:11434`, which is csf-verify's default. Any other
OpenAI-compatible local server works with `--ai-provider openai-compatible` and `--ai-endpoint`.

**llama.cpp.** Ollama runs llama.cpp underneath and adds model downloads and management. If you
prefer llama.cpp directly, start its server with a GGUF model file and point csf-verify at it:

```bash
llama-server -m qwen3.5-4b.gguf --port 8080
csf-verify check analysis.xlsx --sources sources/ --ai --ai-provider openai-compatible \
  --ai-endpoint http://localhost:8080/v1 --ai-model qwen3.5-4b
```

LM Studio (`http://localhost:1234/v1`), vLLM and [Strata](https://github.com/Niko1221/Strata)
(a local AI app aimed at running larger models on consumer graphics cards) work the same way:
start their local server and give its address with `--ai-endpoint`. With these servers, turn off
the model's "thinking" in the server's own settings for faster answers (see below).

Small models are slower on a CPU: expect a few seconds per question. A full UC2 analysis asks
about 90 questions the first time; answers are cached, so a rerun of the same analysis asks none.

## With your own API key for a hosted provider

If you have an account with a provider, csf-verify can use it. **Your key is read from an
environment variable only**: there is no option for it, and it is never written to a report, the
cache or the terminal.

Anthropic:

```bash
export ANTHROPIC_API_KEY=...        # your own key
csf-verify check analysis.xlsx --sources sources/ --register register.csv \
  --ai --ai-provider anthropic      # uses claude-haiku-5-5 unless you give --ai-model
```

Any OpenAI-compatible service (including OpenAI itself and most other providers):

```bash
export OPENAI_API_KEY=...           # or CSFV_AI_API_KEY
csf-verify check analysis.xlsx --sources sources/ --ai --ai-provider openai-compatible \
  --ai-endpoint https://api.example.com/v1 --ai-model <model name>
```

csf-verify prints, before it starts, which host the claims and passages will be sent to. A hosted
provider charges for each question; `--ai-limit 50` stops after 50 new questions.

## What is sent

For each question, and nothing else:

- the sentence or cell that makes the claim, with the analysis's outcome ID and column;
- the citation text (for example `POL-VPM §3.1`) and the source file's name;
- the cited passage, at most 2,500 characters.

Your other documents, the rest of the analysis, the inventory and the risk register (beyond a cited
row) are never sent. See the [privacy page](../PRIVACY.md#optional-features-that-use-other-services).

## Settings

| Setting | Option | Environment variable | Default |
| --- | --- | --- | --- |
| Turn on | `--ai` | | off |
| Provider | `--ai-provider` | `CSFV_AI_PROVIDER` | `ollama` |
| Model | `--ai-model` | `CSFV_AI_MODEL` | required, except `anthropic` (`claude-haiku-5-5`) |
| Address | `--ai-endpoint` | `CSFV_AI_ENDPOINT` | the provider's |
| API key | | `CSFV_AI_API_KEY`, else `ANTHROPIC_API_KEY` or `OPENAI_API_KEY` | none |
| Question limit | `--ai-limit` | | none |
| Cache | `--ai-cache` / `--no-ai-cache` | | on, in `.csf-verify-cache/ai.sqlite` |
| Extra request fields | | `CSFV_AI_OPTIONS` (a JSON object) | none |

`CSFV_AI_OPTIONS` is added to every request, for servers that need something extra. With the
`ollama` provider it defaults to `{"reasoning_effort": "none"}`, which turns off the model's
"thinking": on a computer without a GPU, a thinking model took about 40 seconds per question and
often used up its whole answer on reasoning. Set `CSFV_AI_OPTIONS='{"reasoning_effort": "low"}'`
to turn it back on. For other servers, check their documentation for the equivalent setting.

The cache is a small SQLite file holding each answer, keyed by a hash of the model, prompt version,
claim and passage. Delete the folder to clear it.

## Measuring a model: `csf-verify ai eval`

Small models make mistakes. Before relying on one, measure it:

```bash
csf-verify ai eval --ai-model qwen3.5:4b
```

This asks the model about 33 labelled claims on the fictional example's sources (15 supported, 8
overstated, 10 unsupported) and prints how often it agrees, how many unsupported and overstated
claims it caught, and how many supported claims it wrongly flagged. Use `--cases` and `--sources`
for your own labelled cases, and `--out results.json` to keep every answer.

### Measured results

Run on 2026-12-11 with csf-verify 0.6.0 and Ollama 0.40.22 on a laptop with no usable GPU (AMD
Ryzen, 16 threads, 30 GB of memory). The models ran with thinking turned off, which is the default.

| Model | Download | Agreement | Unsupported caught | Overstated caught | False alarms | Median time per question |
| --- | --- | --- | --- | --- | --- | --- |
| `qwen3.5:4b` | 3.3 GB | 91% (30 of 33) | 10 of 10 | 5 of 8 | 0 of 15 | 7.2 s |
| `gemma4:e4b` | 6.6 GB | 91% (30 of 33) | 7 of 10 | 8 of 8 | 0 of 15 | 4.3 s |

Both models flagged all 18 problem claims and none of the 15 supported ones. They disagreed with
the labels only on how serious a problem was. Qwen called three overstated claims unsupported, and
Gemma called three plainly wrong claims overstated. In a report, that is the difference between a
warning and an info finding.

With thinking turned on, `qwen3.5:4b` took about 40 seconds per question and answered none of the
cases within its token limit.

These are 33 short, synthetic cases, so treat them as a sanity check, not a guarantee. Real
analyses are messier. Read the passage quoted in each AI finding before acting on it.

## Not in the browser page

The browser page (`csf-verify ui`) runs only the deterministic checks in v0.6. The AI-assisted
checks need the command line.
