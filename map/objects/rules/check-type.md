---
type: object
cluster: rules
universe: live
status: verified
verified: 2026-12-17
commit: f0d670d
entity: src/csf_verify/checks/registry.py
description: A generic, pure Python check (27 of them) that rules call by name with parameters.
---

# Check type

A module in `src/csf_verify/checks/` with a pure `check(ctx, params) -> list[Finding]` and a
parameter model `P`, registered by module name. Rules pick one with `check:`.

## Why this shape

Check types hold no NIST text, so the same code serves every use case, variant and future draft;
the profile supplies the specifics. Pure functions keep them deterministic and runnable under
Pyodide.

## Shape

- The 27 modules: `src/csf_verify/checks/registry.py:43`; registry keyed by module name: `:73`
- An optional `needs(ctx, params)` says which inputs were missing, so the report lists the rule
  as not run (or run in part): `src/csf_verify/checks/registry.py:82`
- What a check can read: `CheckContext`, `src/csf_verify/checks/context.py:53`; findings are
  built with `ctx.finding()`: `:71`

## Connected to

- **owns:** its `P` parameter model
- **owned-by:** the registry
- **joins:** [rule](rule.md) (by name), [finding](../outputs/finding.md), every [input](../inputs/analysis.md) via `CheckContext`
- **looks-like-but-is-not:** a [rule](rule.md); the `csf-verify check` command

## If you change this

- **Hits:** every rule using it across all profiles; `schemas/profile.schema.json` if `P`
  changes (`scripts/gen_schemas.py`); its tests in `tests/checks/`; golden files.
- **Does not hit:** profiles that don't use it; the AI layer (except `citation_support`).

## Surfaces

| Surface | Role |
|---|---|
| engine | calls each rule's check: `src/csf_verify/engine.py:176` |
| browser page | the same code under Pyodide, so no compiled dependencies |

## See

- Source: [checks/registry.py](../../../src/csf_verify/checks/registry.py)
