"""CSF 2.0 Core: identifiers, levels and outcome text from the vendored snapshot.

Other NIST catalogs whose outcomes a CSF profile may select (the Privacy Framework 1.0 Core,
for the Genomic Data community profile) are loaded the same way with ``load_catalog``.
"""

from __future__ import annotations

import hashlib
import json
import re
from dataclasses import dataclass
from functools import cache
from importlib import resources

# Two-digit Subcategory numbers are CSF 2.0's; one digit ("ID.AM-1") is CSF 1.1's. Both are read
# whole, so a CSF 1.1 Subcategory is not mistaken for its Category. The ID must end the token: an
# identifier from another catalog that starts like a CSF one ("ID.IM-P1", a Privacy Framework
# outcome) is kept whole, so the Core ID check reports it instead of reading it as "ID.IM". A full
# stop ends the ID unless a digit follows it ("GV.OC-01.The mission" is GV.OC-01; "GV.OC-01.1" is
# not a CSF ID). The group is atomic, so a rejected ID is never shortened to a shorter valid one.
# A Privacy Framework Function ("ID-P") is read like a CSF Function code with "-P" after it.
OUTCOME_ID_RE = re.compile(r"^\s*(?>([A-Z]{2}(?:-P|\.[A-Z]{2}(?:-[A-Za-z0-9]+)?)?))(?![\w-]|\.\d)")
CSF11_SUBCATEGORY_RE = re.compile(r"([A-Z]{2}\.[A-Z]{2})-(\d)")


@dataclass(frozen=True)
class Element:
    id: str
    level: str  # function | category | subcategory
    text: str
    name: str = ""  # Functions and Categories: "Govern", "Organizational Context", ...

    @property
    def function(self) -> str:
        return self.id[:2]

    @property
    def category(self) -> str | None:
        return self.id[:5] if self.level != "function" else None


@dataclass(frozen=True)
class Withdrawn:
    """A CSF 1.1 element that CSF 2.0 withdrew, with NIST's reason and where it went."""

    id: str
    level: str
    text: str
    reason: str  # NIST's wording: "Incorporated into GV.OC-01", "Moved to PR.AA", ...
    incorporated_into: tuple[str, ...] = ()
    moved_to: tuple[str, ...] = ()


@dataclass(frozen=True)
class Outdated:
    """An identifier that is not in the CSF 2.0 Core but that CSF 1.1 used."""

    given: str  # as written: "ID.AM-1", "ID.AM-06", "PR.AC"
    csf20_id: str  # in CSF 2.0 form: "ID.AM-01", "ID.AM-06", "PR.AC"
    current: Element | None  # the CSF 2.0 outcome that kept the number, if any
    withdrawn: Withdrawn | None  # NIST's withdrawal record, if it was withdrawn


@dataclass(frozen=True)
class Core:
    version: str
    sha256: str
    source: str
    elements: tuple[Element, ...]
    withdrawn: tuple[Withdrawn, ...] = ()
    # How messages name the catalog ("CSF 2.0", "Privacy Framework 1.0") and, for a catalog
    # other than the CSF, the shape of its identifiers (from the snapshot), so a mistyped one
    # is recognized as meant for it.
    label: str = ""
    id_pattern: str = ""

    @property
    def name(self) -> str:
        return self.label or f"CSF {self.version}"

    def claims(self, outcome_id: str) -> bool:
        """Whether ``outcome_id`` has this catalog's identifier shape (only for catalogs whose
        snapshot gives one)."""
        return bool(self.id_pattern) and re.fullmatch(self.id_pattern, outcome_id) is not None

    @property
    def by_id(self) -> dict[str, Element]:
        return {e.id: e for e in self.elements}

    def ids(self, level: str | None = None) -> list[str]:
        if level in (None, "all"):
            return [e.id for e in self.elements]
        return [e.id for e in self.elements if e.level == level]

    def get(self, outcome_id: str) -> Element | None:
        return self.by_id.get(outcome_id)

    def outdated(self, outcome_id: str) -> Outdated | None:
        """Where a CSF 1.1 identifier went in CSF 2.0, from NIST's withdrawal records.

        ``ID.AM-1`` (CSF 1.1 numbering) continues as ``ID.AM-01``; ``ID.AM-06`` and ``PR.AC`` were
        withdrawn, and NIST records where their outcomes went. Returns None for anything else,
        including identifiers that are in the CSF 2.0 Core.
        """
        m = CSF11_SUBCATEGORY_RE.fullmatch(outcome_id)
        csf20 = f"{m.group(1)}-{int(m.group(2)):02d}" if m else outcome_id
        withdrawn = {w.id: w for w in self.withdrawn}.get(csf20)
        current = self.get(csf20) if m else None
        if withdrawn is None and current is None:
            return None
        return Outdated(outcome_id, csf20, current, withdrawn)


# Word, Excel and AI tools often write a Subcategory's hyphen as a typographic dash (en dash,
# non-breaking hyphen, minus sign) and can leave invisible zero-width characters or a byte order
# mark in a cell. Read as written, "GV.OC–01" would become the Category GV.OC, so these are
# normalized before the ID is read.
_ID_DASH_RE = re.compile(r"^(\s*[A-Z]{2}\.[A-Z]{2})[\u2010\u2011\u2012\u2013\u2014\u2212](?=\d)")
_INVISIBLE_RE = re.compile(r"[\u200b\u200c\u200d\u2060\ufeff]")


def normalize_id_text(value: str) -> str:
    """``value`` with invisible characters removed and a typographic dash after a Category ID
    turned into a hyphen, so that the outcome ID at its start reads as intended."""
    return _ID_DASH_RE.sub(r"\1-", _INVISIBLE_RE.sub("", value or ""))


def parse_outcome_id(value: str) -> str:
    """Return the outcome ID at the start of a cell (``"GV.OC-01: text"`` -> ``"GV.OC-01"``)."""
    text = normalize_id_text(value)
    match = OUTCOME_ID_RE.match(text)
    return match.group(1) if match else text.strip()


def level_of(outcome_id: str) -> str | None:
    if re.fullmatch(r"[A-Z]{2}", outcome_id):
        return "function"
    if re.fullmatch(r"[A-Z]{2}\.[A-Z]{2}", outcome_id):
        return "category"
    if re.fullmatch(r"[A-Z]{2}\.[A-Z]{2}-\d{2}", outcome_id):
        return "subcategory"
    return None


def load_core_bytes(data: bytes) -> Core:
    raw = json.loads(data.decode("utf-8"))
    elements = tuple(
        Element(e["id"], e["level"], e["text"], e.get("name", "")) for e in raw["elements"]
    )
    withdrawn = tuple(
        Withdrawn(
            w["id"],
            w["level"],
            w["text"],
            w["reason"],
            tuple(w.get("incorporated_into", ())),
            tuple(w.get("moved_to", ())),
        )
        for w in raw.get("withdrawn", ())
    )
    return Core(
        version=str(raw["version"]),
        sha256=hashlib.sha256(data).hexdigest(),
        source=str(raw["source"]["document"]),
        elements=elements,
        withdrawn=withdrawn,
        label=str(raw.get("label", "")),
        id_pattern=str(raw.get("id_pattern", "")),
    )


CSF = "csf-2.0"
# Catalogs a profile can name in a rule's params, by snapshot file name (core/data/<name>.json).
CATALOGS = (CSF, "privacy-framework-1.0")


@cache
def load_catalog(name: str) -> Core:
    """A packaged catalog snapshot by name: ``csf-2.0`` (the CSF Core) or
    ``privacy-framework-1.0``."""
    if name not in CATALOGS:
        raise ValueError(f"unknown catalog {name!r}; available: {', '.join(CATALOGS)}")
    data = resources.files("csf_verify.core").joinpath(f"data/{name}.json").read_bytes()
    return load_core_bytes(data)


def load_core() -> Core:
    return load_catalog(CSF)
