---
type: object
cluster: ai
universe: live
status: verified
verified: 2026-12-17
commit: f0d670d
entity: src/csf_verify/ai/judge.py
description: The optional model that answers one question - does this passage support this claim - with --ai only.
---

# Judge

The AI layer's one interface (Python: `Judge` protocol), with adapters for OpenAI-compatible
endpoints (Ollama included) and Anthropic, and a SQLite cache. Off by default.

## Why this shape

Deterministic checks come first and never change; the AI only adds `ai-advisory` findings. One
narrow question per citation, one passage at a time, plain HTTP with the standard library, so no
provider lock-in and nothing more of a document leaves the machine than needed.

## Shape

- Protocol: `src/csf_verify/ai/judge.py:34`; prompt version: `:14`; prompt file: `src/csf_verify/ai/prompts/support-v1.txt`
- Adapters (the only modules that talk to a provider): `src/csf_verify/ai/adapters/openai_compat.py:16`,
  `src/csf_verify/ai/adapters/anthropic.py:37`, HTTP helper `src/csf_verify/ai/adapters/_http.py:16`
- Settings and factory: `src/csf_verify/ai/config.py:57`, `:101`; cache: `src/csf_verify/ai/cache.py:19`
- Used by the `citation_support` check type in `profiles/ai-advisory/`; recorded as `run.ai`:
  `src/csf_verify/engine.py:116`

## Connected to

- **owns:** adapters, cache, prompt
- **owned-by:** the AI layer (`src/csf_verify/ai/`)
- **joins:** [citation](../inputs/citation.md), [source](../inputs/source.md) passages, [finding](../outputs/finding.md) (`layer: ai-advisory`)
- **looks-like-but-is-not:** a deterministic check

## If you change this

- **Hits:** `tests/ai/` (fake judge only, never a live model), `profiles/ai-advisory/`,
  `PROMPT_VERSION` (invalidates the cache), `tests/test_privacy.py` (network only in adapters),
  `docs/guide/ai.md`, `docs/PRIVACY.md`.
- **Does not hit:** deterministic findings or golden files (runs without `--ai`).

## Surfaces

| Surface | Role |
|---|---|
| model providers | receive one claim and one passage |
| CLI | `--ai`, `--ai-model`, `--ai-limit`, `--ai-cache` |

## See

- Source: [ai/judge.py](../../../src/csf_verify/ai/judge.py)
