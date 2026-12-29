# csf-verify - where things live and where to go

`csf-verify` checks AI-generated NIST CSF 2.0 analyses (SP 1353 Use Cases 1-3) against checks
from NIST's prompts, the CSF 2.0 Core and the organization's own sources, and writes a report for
the human reviewer. It verifies; it never generates analyses or declares anyone "compliant".

**Before any change, read [map/_shared/rules.md](map/_shared/rules.md).** It holds the rules no
change may break (rules live in profiles, every rule cites its source, deterministic output, the
offline report, the browser page runs the same code, data hygiene).

## Where things live

| Folder | What it holds |
|---|---|
| `src/csf_verify/` | the package: engine, checks, loaders, reports, browser page, AI layer |
| `profiles/` | the rules, as YAML: `csf-2.0/`, `sp1353-ipd/`, `sp1353-ipd-abbreviated/`, `ai-advisory/` |
| `reference/` | pinned NIST source files with SHA256; check rules against these |
| `examples/` | synthetic example pack with golden `expected/` reports; NIST's Halverston files |
| `reproducibility/` | saved AI answers, repeat-run scripts, recorded findings, the prompt for an independent check |
| `tests/` | unit, property, adversarial, regression, golden and browser tests |
| `docs/` | docs site; `docs/rules/` and `docs/validation.md` are generated |
| `schemas/` | JSON schemas, generated from the models |
| `scripts/` | regenerate golden files, rule docs, schemas, the Core snapshot, examples |
| `map/` | the system map: what each part is and what a change to it hits |

Folder by folder: [map/_shared/layout.md](map/_shared/layout.md).

## Route by task

| If you are | Go to |
|---|---|
| changing anything | [rules](map/_shared/rules.md), then the object card for what you touch: [map/AGENTS.md](map/AGENTS.md) |
| asking "what else moves if I change X" | [map/AGENTS.md](map/AGENTS.md) |
| adding a rule, check type, AI provider or NIST version | [how-to-add](map/_shared/how-to-add.md) |
| running tests, lint, the demo or a regenerate script | [commands](map/_shared/commands.md) |
| checking what NIST's prompts ask per use case | [SP 1353 prompt rules](map/_shared/sp1353-prompt-rules.md) |
| writing code, messages, docs or commits | [style](map/_shared/style.md) |
| wondering whether something was already decided | [decisions](map/_shared/decisions.md) |
| releasing | `RELEASING.md` at the repository root (some steps cannot be undone; not in the sdist) |
| reading the product intent or design | [product spec](docs/product-spec.md), [technical design](docs/technical-design.md) |

## Done means

Before calling work done, run the checks in
[commands: before declaring work done](map/_shared/commands.md#before-declaring-work-done).
