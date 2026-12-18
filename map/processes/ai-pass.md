---
type: process
status: verified
verified: 2026-12-18
commit: 33731f9
description: With --ai, ask a model whether each cited passage supports its claim; advisory findings only.
consumes: [../objects/inputs/citation.md, ../objects/inputs/source.md, ../objects/ai/judge.md]
produces: [../objects/outputs/finding.md]
---

# AI pass

The optional step that `csf-verify check --ai` adds: the `ai-advisory.<uc>` profile's
`citation_support` rules.

## Input → Movement → Output

For each citation in the configured columns, the check finds the one passage the citation points
to and asks the judge whether it supports the claim. A verdict listed in the rule's params
becomes an `ai-advisory` finding that records model, prompt version, passage and answer.

## Why this shape

Deterministic checks decide; the model only adds advisory notes. One claim and one passage per
question keeps the model's job narrow and sends as little of a document as possible.

## Steps

1. CLI builds the judge from `--ai-*` options, wrapped in the cache: `src/csf_verify/ai/config.py:101`, `src/csf_verify/ai/cache.py:19`
2. Engine adds `ai-advisory.<uc>` to the run: `src/csf_verify/engine.py:154`
3. For each citation, find the passage: `src/csf_verify/checks/citation_support.py:68`
4. Ask the judge (cache keyed on prompt version, model, claim, passage): `src/csf_verify/checks/citation_support.py:78`, `src/csf_verify/ai/judge.py:98`
5. Record calls, cache hits and whether the limit was reached in `run.ai`: `src/csf_verify/engine.py:116`

## If you change this

- **Hits:** `tests/ai/` (fake judge only), `profiles/ai-advisory/`, `docs/guide/ai.md`,
  `docs/PRIVACY.md`, the cache (change `PROMPT_VERSION` when the prompt changes).
- **Does not hit:** deterministic findings, exit status, golden files.

## Surfaces

| Surface | Role |
|---|---|
| model providers (Ollama, OpenAI-compatible, Anthropic) | answer one question per citation |

## See

- Objects: [judge](../objects/ai/judge.md), [citation](../objects/inputs/citation.md)
- Source: [checks/citation_support.py](../../src/csf_verify/checks/citation_support.py)
