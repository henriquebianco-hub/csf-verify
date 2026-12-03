"""Loaders turn input files into typed models. Every loader accepts bytes plus a file name, so
the same code runs from the CLI and, later, in the browser build."""

from __future__ import annotations

import hashlib
from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class InputFile:
    """An input file's name (no directories, so reports are machine-independent) and bytes."""

    name: str
    data: bytes

    @property
    def sha256(self) -> str:
        return hashlib.sha256(self.data).hexdigest()

    @property
    def suffix(self) -> str:
        return Path(self.name).suffix.lower()

    @property
    def stem(self) -> str:
        return Path(self.name).stem

    @classmethod
    def from_path(cls, path: str | Path) -> InputFile:
        p = Path(path)
        return cls(name=p.name, data=p.read_bytes())


def clean_text(value: object) -> str:
    """Cell value as text: None -> "", line breaks normalized, outer whitespace stripped."""
    if value is None:
        return ""
    if isinstance(value, float) and value.is_integer():
        value = int(value)
    if hasattr(value, "isoformat") and not isinstance(value, str):
        text = str(value.isoformat())
        return text[:10] if text.endswith("T00:00:00") else text
    return str(value).replace("\r\n", "\n").replace("\r", "\n").strip()
