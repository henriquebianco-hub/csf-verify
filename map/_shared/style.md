# Style - code, messages, docs and commits

- Python 3.11+, type hints everywhere, mypy strict on `src/`.
- Small pure functions; I/O only in loaders, CLI and reporters.
- Finding messages are short, neutral and specific: what the row says, which rule, why it fails.
  No "non-compliant" language.
- User-facing docs are written for compliance practitioners, not developers: plain English,
  short sentences, examples first.
- Commit messages: imperative mood, one logical change per commit.
