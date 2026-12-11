"""String similarity, in pure Python so the checks also run in the browser (Pyodide).

``ratio`` and ``token_set_ratio`` give the same scores as RapidFuzz's ``fuzz.ratio`` and
``fuzz.token_set_ratio`` (normalized Indel similarity, 0 to 100); tests/test_fuzzy.py compares
them on many strings.
"""

from __future__ import annotations


def _lcs(a: str, b: str) -> int:
    """Length of the longest common subsequence."""
    if len(a) < len(b):
        a, b = b, a
    prev = [0] * (len(b) + 1)
    for ca in a:
        cur = [0]
        for j, cb in enumerate(b, 1):
            cur.append(prev[j - 1] + 1 if ca == cb else max(prev[j], cur[j - 1]))
        prev = cur
    return prev[-1]


def indel_distance(a: str, b: str) -> int:
    return len(a) + len(b) - 2 * _lcs(a, b)


def _norm(distance: int, lensum: int) -> float:
    return 100.0 if lensum == 0 else 100.0 - 100.0 * distance / lensum


def ratio(a: str, b: str) -> float:
    return _norm(indel_distance(a, b), len(a) + len(b))


def token_set_ratio(a: str, b: str) -> float:
    if not a or not b:
        return 0.0
    tokens_a, tokens_b = set(a.split()), set(b.split())
    if not tokens_a or not tokens_b:
        return 0.0
    sect = tokens_a & tokens_b
    diff_ab, diff_ba = tokens_a - tokens_b, tokens_b - tokens_a
    if sect and (not diff_ab or not diff_ba):
        return 100.0
    ab, ba = " ".join(sorted(diff_ab)), " ".join(sorted(diff_ba))
    sect_len = len(" ".join(sect))
    sep = 1 if sect_len else 0
    sect_ab_len, sect_ba_len = sect_len + sep + len(ab), sect_len + sep + len(ba)
    result = _norm(indel_distance(ab, ba), sect_ab_len + sect_ba_len)
    if not sect_len:
        return result
    sect_ab = _norm(sep + len(ab), sect_len + sect_ab_len)
    sect_ba = _norm(sep + len(ba), sect_len + sect_ba_len)
    return max(result, sect_ab, sect_ba)
