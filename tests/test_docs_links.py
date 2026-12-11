"""Relative links in the user-facing docs point to files (and headings) that exist."""

from __future__ import annotations

import re
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
GUIDE = ROOT / "docs" / "guide"
DOCS = sorted(
    [
        *ROOT.glob("*.md"),
        *GUIDE.glob("*.md"),
        *(ROOT / "docs").glob("*.md"),
        *(ROOT / "docs" / "rules").glob("*.md"),
    ]
)
REPO = "https://github.com/henriquebianco-hub/csf-verify/blob/main/"
LINK = re.compile(r"\]\(([^)\s]+)\)")


def _anchors(path: Path) -> set[str]:
    """GitHub-style heading anchors."""
    out = set()
    in_code = False
    for line in path.read_text("utf-8").splitlines():
        if line.startswith("```"):
            in_code = not in_code
        elif line.startswith("#") and not in_code:
            text = line.lstrip("#").strip().lower()
            text = re.sub(r"[^\w\- ]", "", text)
            out.add(text.replace(" ", "-"))
    return out


@pytest.mark.parametrize("doc", DOCS, ids=lambda p: str(p.relative_to(ROOT)))
def test_relative_links_resolve(doc: Path) -> None:
    """Relative links, and links to files in this repository on GitHub, point to real files."""
    broken = []
    for target in LINK.findall(doc.read_text("utf-8")):
        if target.startswith(REPO):  # a repository file linked from the docs site
            path_part, _, anchor = target[len(REPO) :].partition("#")
            dest = ROOT / path_part
        elif re.match(r"[a-z]+:", target):
            continue
        else:
            path_part, _, anchor = target.partition("#")
            dest = (doc.parent / path_part).resolve() if path_part else doc
        if not dest.exists() or (anchor and dest.suffix == ".md" and anchor not in _anchors(dest)):
            broken.append(target)
    assert broken == []
