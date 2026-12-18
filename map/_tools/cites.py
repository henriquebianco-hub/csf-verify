#!/usr/bin/env python3
"""Print every `path:line` citation in the map's cards with the line it points at today.

    python -I map/_tools/cites.py [--missing]

Run from the repository root after code has moved, read the output, and fix any citation whose
line no longer shows what the card means. A bare `:N` after a path on the same line reuses that
path. --missing prints only citations whose file or line does not exist, and exits 1 if any.
Standard library only.
"""

from __future__ import annotations

import re
import sys
from pathlib import Path

MAP = Path(__file__).resolve().parents[1]
ROOT = MAP.parent
CITE = re.compile(r"`(?:([\w./-]+\.(?:py|yaml|yml|j2|json|js|toml)))?:(\d+)`")


def main(argv: list[str]) -> int:
    missing_only = "--missing" in argv
    missing = 0
    for card in sorted(MAP.rglob("*.md")):
        if any(part.startswith("_") for part in card.relative_to(MAP).parts[:-1]):
            continue
        for line in card.read_text("utf-8").splitlines():
            last = None
            for m in CITE.finditer(line):
                last = m.group(1) or last
                if last is None:
                    continue
                n = int(m.group(2))
                path = ROOT / last
                lines = path.read_text("utf-8").splitlines() if path.is_file() else []
                text = lines[n - 1].strip() if 0 < n <= len(lines) else None
                if text is None:
                    missing += 1
                if text is None or not missing_only:
                    shown = "MISSING" if text is None else text[:80]
                    print(f"{card.relative_to(MAP)}  {last}:{n}  | {shown}")
    return 1 if missing else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
