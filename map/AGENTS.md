# csf-verify system map - what each part is and what a change hits

A map of the `csf-verify` repository for agents and people about to change it. The code stays the
source of truth: every card cites the file and line that owns a fact, and never restates it.

## Where things live

| Folder | What it holds |
|---|---|
| [CONTEXT.md](CONTEXT.md) | how to walk the map; live vs ghost parts; names that mean two things |
| `objects/` | one card per noun, in five clusters: [objects/CONTEXT.md](objects/CONTEXT.md) |
| `_shared/` | the rules and how-tos for working in the repo (moved from `CLAUDE.md`) |
| `_meta/` | [schema.md](_meta/schema.md): card types, fields, statuses |
| `_templates/` | blank cards: a new card is a copy of `object.md` or `process.md` |
| `_tools/` | `index.py` writes each cluster's `_index.md`; `links.py` checks every link |

## Route by task

| If you are | Go to | Then stop at |
|---|---|---|
| about to change a part of the code | its cluster's `_index.md`, then the card | the card's "If you change this" |
| asking what a word means here | [CONTEXT.md](CONTEXT.md#names-that-mean-two-things) | |
| adding a card | copy `_templates/object.md`, then `python -I map/_tools/index.py map/objects/<cluster>` | `python -I map/_tools/links.py map` passes |

Not yet built: `processes/` (check run, browser run, AI pass, regenerate, release) and
`effects/` (the change-impact index). They come after the object cards are checked.

## The one rule

A card says `status: verified` only with a date, a commit and citations. When code and card
disagree, the code wins: fix the card, or mark it `stale`.
