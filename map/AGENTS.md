# csf-verify system map - what each part is and what a change hits

A map of the `csf-verify` repository for agents and people about to change it. The code stays the
source of truth: every card cites the file and line that owns a fact, and never restates it.

## Where things live

| Folder | What it holds |
|---|---|
| [CONTEXT.md](CONTEXT.md) | how to walk the map; live vs ghost parts; names that mean two things |
| `effects/` | [effects/CONTEXT.md](effects/CONTEXT.md): which cards to open for each kind of change, and what points in from outside |
| `objects/` | one card per noun, in five clusters: [objects/CONTEXT.md](objects/CONTEXT.md) |
| `processes/` | one card per movement that runs: [processes/_index.md](processes/_index.md) |
| `_shared/` | the rules and how-tos for working in the repo (moved from `CLAUDE.md`) |
| `_meta/` | [schema.md](_meta/schema.md): card types, fields, statuses |
| `_templates/` | blank cards: a new card is a copy of `object.md` or `process.md` |
| `_tools/` | `index.py` writes `_index.md`; `links.py` checks links; `cites.py` lists every citation's current line |

## Route by task

| If you are | Go to | Then stop at |
|---|---|---|
| about to change a part of the code | [effects/CONTEXT.md](effects/CONTEXT.md), then the cards it names | each card's "If you change this" |
| asking what a noun is | its cluster's `_index.md` under `objects/`, then the card | the card's See link |
| asking how a run, release or regeneration works | [processes/_index.md](processes/_index.md) | the process card's steps |
| asking what a word means here | [CONTEXT.md](CONTEXT.md#names-that-mean-two-things) | |
| adding or updating a card | copy from `_templates/`, then `python -I map/_tools/index.py map/objects/<cluster>` (or `map/processes`) | `python -I map/_tools/links.py map` passes |
| re-verifying cards after code moved | `python -I map/_tools/cites.py`, fix lines that no longer match, update `verified:` and `commit:` | every citation shows the line it means |

## The one rule

A card says `status: verified` only with a date, a commit and citations. When code and card
disagree, the code wins: fix the card, or mark it `stale`.
