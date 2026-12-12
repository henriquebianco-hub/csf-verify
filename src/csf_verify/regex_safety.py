"""Reject user-supplied regular expressions that can backtrack catastrophically.

Python's ``re`` has no execution timeout. A pattern such as ``(a+)+$`` can hang the process on a
single cell. Citation and record patterns are small and literal, so a conservative guard is cheap:
reject a quantifier nested directly inside a quantified group, and cap the pattern length.
"""

from __future__ import annotations

import re

MAX_PATTERN = 2000

# A group whose last atom is quantified and which is itself quantified: (a+)+, (\w+)*, ([a-z]+){2,}.
# A group with a literal after the quantified atom, such as (?:[a-z]+-)*, is anchored by that
# literal and is not rejected.
_NESTED_QUANTIFIER = re.compile(
    r"\(\?*:?\s*(?:\\[wWsSdD]|\[[^\]]*\]|\.|[A-Za-z0-9])\s*(?:[+*]|\{\d*,?\d*\})\s*\)"
    r"\s*(?:[+*]|\{\d*,?\d*\})"
)


def problem(pattern: str) -> str | None:
    """A short explanation when ``pattern`` is unsafe or too large, otherwise ``None``."""
    if len(pattern) > MAX_PATTERN:
        return f"is longer than {MAX_PATTERN} characters"
    if _NESTED_QUANTIFIER.search(pattern):
        return (
            "nests a quantifier inside a quantified group, which can backtrack catastrophically; "
            "simplify it (for example, replace (\\w+)* with \\w*)"
        )
    return None
