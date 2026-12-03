"""CSF 2.0 Core: identifiers, levels and outcome text from the vendored snapshot."""

from __future__ import annotations

import hashlib
import json
import re
from dataclasses import dataclass
from functools import cache
from importlib import resources

OUTCOME_ID_RE = re.compile(r"^\s*([A-Z]{2}(?:\.[A-Z]{2}(?:-\d{2})?)?)\b")


@dataclass(frozen=True)
class Element:
    id: str
    level: str  # function | category | subcategory
    text: str
    name: str = ""  # Functions only: "Govern", "Identify", ...

    @property
    def function(self) -> str:
        return self.id[:2]

    @property
    def category(self) -> str | None:
        return self.id[:5] if self.level != "function" else None


@dataclass(frozen=True)
class Core:
    version: str
    sha256: str
    source: str
    elements: tuple[Element, ...]

    @property
    def by_id(self) -> dict[str, Element]:
        return {e.id: e for e in self.elements}

    def ids(self, level: str | None = None) -> list[str]:
        if level in (None, "all"):
            return [e.id for e in self.elements]
        return [e.id for e in self.elements if e.level == level]

    def get(self, outcome_id: str) -> Element | None:
        return self.by_id.get(outcome_id)


def parse_outcome_id(value: str) -> str:
    """Return the outcome ID at the start of a cell (``"GV.OC-01: text"`` -> ``"GV.OC-01"``)."""
    match = OUTCOME_ID_RE.match(value or "")
    return match.group(1) if match else (value or "").strip()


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
    return Core(
        version=str(raw["version"]),
        sha256=hashlib.sha256(data).hexdigest(),
        source=str(raw["source"]["document"]),
        elements=elements,
    )


@cache
def load_core() -> Core:
    data = resources.files("csf_verify.core").joinpath("data/csf-2.0.json").read_bytes()
    return load_core_bytes(data)
