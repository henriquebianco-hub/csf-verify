"""Find what a citation points to in the source documents: the document it names and the
passage (section, paragraph or line) at its locator.

Used by ``citation_in_sources`` (does the cited place exist?) and by the AI-assisted check
(which sends only the cited passage to a model, never a whole document).
"""

from __future__ import annotations

import re
from dataclasses import dataclass

from csf_verify.models import Citation, RegisterEntry, Source

MAX_PASSAGE = 2500  # characters sent for one citation
_NUMBERED = re.compile(r"^\W*(?:section\s+)?([0-9]+(?:\.[0-9]+)*)[a-z]?(?:[.)\s]|$)", re.I)
_HEADING = re.compile(r"^(#{1,6})\s")


def words(text: str) -> set[str]:
    return set(re.findall(r"[a-z0-9]+", text.lower()))


def documents_named(name: str, sources: list[Source]) -> list[Source]:
    """Sources whose file name or first line contains every word of ``name``."""
    wanted = words(name)
    found = []
    for s in sources:
        first = s.text.strip().splitlines()[0] if s.text.strip() else ""
        if wanted and (wanted <= words(s.path) | words(s.title) or wanted <= words(first)):
            found.append(s)
    return found


def entry_documents(entry: RegisterEntry, sources: list[Source]) -> list[Source]:
    """The source files a register entry names: by its path, else by the words of its title
    (with any version number left out: "Handbook v1.0")."""
    if entry.path:
        found = [s for s in sources if s.path == entry.path.replace("\\", "/").split("/")[-1]]
        if found:
            return found
    if not entry.title:
        return []
    return (
        documents_named(entry.title, sources)
        or documents_named(re.sub(r"\bv?[0-9]+(?:\.[0-9]+)*\b", "", entry.title), sources)
        or _best_named(entry.title, sources)
    )


def _name_words(source: Source) -> set[str]:
    """The words of a file name, without version numbers ("v1", "0")."""
    return {w for w in words(source.path.rsplit(".", 1)[0]) if not re.fullmatch(r"v?[0-9]+", w)}


def _best_named(text: str, sources: list[Source]) -> list[Source]:
    """The one source whose file name's words ``text`` mostly contains (at least 60%, and more
    than any other source's), for a register entry that describes its document in a sentence:
    "Standard: Core Banking System Security Requirements Specification, sections 1-4"."""
    given = words(text)
    scores = sorted(
        (
            (len(_name_words(s) & given) / len(_name_words(s)), s.path)
            for s in sources
            if _name_words(s)
        ),
        reverse=True,
    )
    if not scores or scores[0][0] < 0.6 or (len(scores) > 1 and scores[1][0] == scores[0][0]):
        return []
    return [s for s in sources if s.path == scores[0][1]]


def _clean_locator(locator: str) -> str:
    return locator.strip().lstrip("§").strip().rstrip(".")


def _start_pattern(loc: str) -> re.Pattern[str]:
    if re.fullmatch(r"[0-9]+(?:\.[0-9]+)*[a-z]?", loc):
        return re.compile(rf"^\W*(?:section\s+)?{re.escape(loc)}(?:[.)\s]|$)", re.I)
    return re.compile(re.escape(loc), re.I)


def has_section(text: str, locator: str) -> bool:
    rx = _start_pattern(_clean_locator(locator))
    return any(rx.search(line) for line in text.splitlines())


def _depth(number: str) -> int:
    return number.count(".") + 1


def _block(lines: list[str], start: int, numbered_depth: int | None) -> str:
    """The lines from ``start`` until the next part at the same or a higher level: a heading
    of the same or a higher level, a paragraph numbered at the same depth or above, or (for a
    plain paragraph) a blank line."""
    first = lines[start]
    heading = _HEADING.match(first)
    level = len(heading.group(1)) if heading else None
    out = [first]
    for line in lines[start + 1 :]:
        h = _HEADING.match(line)
        if h and (level is None or len(h.group(1)) <= level):
            break
        m = _NUMBERED.match(line)
        if numbered_depth is not None and m and not h and _depth(m.group(1)) <= numbered_depth:
            break
        if level is None and numbered_depth is None and not line.strip():
            break
        out.append(line)
    text = "\n".join(out).strip()
    if len(text) > MAX_PASSAGE:
        text = text[:MAX_PASSAGE].rstrip() + " […]"
    return text


def section_text(text: str, locator: str) -> str | None:
    """The text of the section or paragraph ``locator`` names (for example "3.2"), or None."""
    loc = _clean_locator(locator)
    rx = _start_pattern(loc)
    lines = text.splitlines()
    numbered = re.fullmatch(r"[0-9]+(?:\.[0-9]+)*[a-z]?", loc) is not None
    for i, line in enumerate(lines):
        if rx.search(line):
            depth = _depth(re.sub(r"[a-z]$", "", loc)) if numbered else None
            return _block(lines, i, depth)
    return None


def lines_with_id(source: Source, target_id: str) -> str | None:
    """The part of ``source`` that mentions ``target_id``: its section if it is in a heading,
    otherwise its paragraph; for a CSV file, the header line and the matching rows."""
    rx = re.compile(rf"(?<![\w-]){re.escape(target_id)}(?![\w-])")
    lines = source.text.splitlines()
    hits = [i for i, line in enumerate(lines) if rx.search(line)]
    if not hits:
        return None
    if source.path.lower().endswith(".csv") and lines:
        rows = [lines[0], *(lines[i] for i in hits if i != 0)]
        return "\n".join(rows)[:MAX_PASSAGE]
    return _block(lines, hits[0], None)


@dataclass(frozen=True)
class Passage:
    document: str  # the source file's name
    text: str


_ID_TOKEN = re.compile(r"(?<![\w-])[A-Z][A-Z0-9]*-[A-Z0-9]+(?:-[A-Z0-9]+)*(?![\w-])")


def find_passage(
    citation: Citation,
    sources: list[Source],
    register: list[RegisterEntry] | None = None,
    document_kinds: tuple[str, ...] = (),
) -> Passage | None:
    """The cited passage, or None when it cannot be pinned down.

    A citation with a locator names a document (through the register, or by name for
    ``document_kinds``) and a section in it. A citation without one is an ID (a risk, a
    control, an interview) looked up word for word: in the document the register names for
    it, through an ID the register entry's title gives (an AI's "RR-05: risk R-05"), or in any
    source. A whole document is never returned: the model is asked about a passage.
    """
    docs: list[Source] = []
    aliases: list[str] = []
    titles: set[str] = set()
    if citation.kind in document_kinds:
        docs = documents_named(citation.target_id, sources)
    else:
        for entry in register or []:
            if entry.id != citation.target_id:
                continue
            if not docs:
                docs = entry_documents(entry, sources)
            aliases += [t for t in _ID_TOKEN.findall(entry.title) if t != citation.target_id]
            titles |= words(entry.title)
    # For an alias, look first in the files whose names share words with the entry's title
    # (a "Risk register R-05" entry: risk-register.csv before the interview notes).
    by_title = sorted(sources, key=lambda s: -len(words(s.path) & titles))
    if citation.locator:
        for doc in docs:
            text = section_text(doc.text, citation.locator)
            if text:
                return Passage(document=doc.path, text=text)
        return None
    for target, pool in (
        (citation.target_id, docs),
        *((alias, by_title) for alias in aliases),
        (citation.target_id, sources),
    ):
        for source in pool:
            text = lines_with_id(source, target)
            if text:
                return Passage(document=source.path, text=text)
    return None
