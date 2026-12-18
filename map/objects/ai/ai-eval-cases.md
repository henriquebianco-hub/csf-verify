---
type: object
cluster: ai
universe: live
status: verified
verified: 2026-12-17
commit: f0d670d
entity: examples/device-lifecycle/ai-eval/cases.yaml
description: Labeled claim and passage pairs for measuring a model before trusting it with --ai.
---

# AI eval cases

`examples/device-lifecycle/ai-eval/cases.yaml`: claims with known answers, run by
`csf-verify ai eval` to measure a model's verdicts before using it.

## Why this shape

Models differ widely in whether they can tell support from mere mention. A fixed, labeled set
gives a repeatable score per model, without any live model in tests or CI.

## Shape

- Case model: `src/csf_verify/ai/evaluate.py:25`; default path: `:76`; run: `:100`
- Command: `src/csf_verify/cli.py:534`

## Connected to

- **owns:** the labeled cases
- **owned-by:** the [example pack](../examples/example-pack.md)
- **joins:** [judge](judge.md), [source](../inputs/source.md) files of the example pack
- **looks-like-but-is-not:** a test fixture (it is run by users against real models)

## If you change this

- **Hits:** the "Measuring a model" section of `docs/guide/ai.md`, `tests/ai/`.
- **Does not hit:** deterministic findings.

## Surfaces

| Surface | Role |
|---|---|
| users | run against their model |

## See

- Source: [ai/evaluate.py](../../../src/csf_verify/ai/evaluate.py)
