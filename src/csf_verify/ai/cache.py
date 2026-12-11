"""SQLite cache of judgments, so a rerun gives the same answers without asking again.

Keyed by a hash of (prompt version, model, claim, passage, citation). It stores the verdict
and rationale only: never an API key, endpoint or file name.
"""

from __future__ import annotations

import sqlite3
from collections.abc import Callable
from dataclasses import replace
from pathlib import Path

from csf_verify.ai.judge import Judge, JudgeContext, JudgeLimitReached, Judgment, cache_key

DEFAULT_PATH = Path(".csf-verify-cache") / "ai.sqlite"


class CachedJudge:
    """Wraps a judge: answers from the cache when it can, and remembers new answers."""

    def __init__(
        self,
        inner: Judge,
        path: Path | None = DEFAULT_PATH,
        limit: int | None = None,
        on_call: Callable[[int], None] | None = None,
    ) -> None:
        self.inner = inner
        self.path = path
        self.limit = limit
        self.on_call = on_call
        self.limited = False
        self.calls = 0
        self.hits = 0
        self._memory: dict[str, Judgment] = {}
        self._db: sqlite3.Connection | None = None
        if path is not None:
            path.parent.mkdir(parents=True, exist_ok=True)
            self._db = sqlite3.connect(path)
            self._db.execute(
                "CREATE TABLE IF NOT EXISTS judgments (key TEXT PRIMARY KEY, verdict TEXT, "
                "rationale TEXT, model TEXT, prompt_version TEXT)"
            )

    @property
    def model(self) -> str:
        return self.inner.model

    def support(self, claim: str, passage: str, context: JudgeContext) -> Judgment:
        key = cache_key(self.model, claim, passage, context)
        if key in self._memory:
            return self._memory[key]
        if self._db is not None:
            row = self._db.execute(
                "SELECT verdict, rationale, model, prompt_version FROM judgments WHERE key = ?",
                (key,),
            ).fetchone()
            if row:
                self.hits += 1
                judgment = Judgment(row[0], row[1], row[2], row[3], cached=True)
                self._memory[key] = judgment
                return judgment
        if self.limit is not None and self.calls >= self.limit:
            self.limited = True
            raise JudgeLimitReached
        self.calls += 1
        if self.on_call:
            self.on_call(self.calls)
        judgment = self.inner.support(claim, passage, context)
        self._memory[key] = replace(judgment, cached=False)
        if self._db is not None:
            with self._db:
                self._db.execute(
                    "INSERT OR REPLACE INTO judgments VALUES (?, ?, ?, ?, ?)",
                    (
                        key,
                        judgment.verdict,
                        judgment.rationale,
                        judgment.model,
                        judgment.prompt_version,
                    ),
                )
        return judgment

    def close(self) -> None:
        if self._db is not None:
            self._db.close()
            self._db = None
