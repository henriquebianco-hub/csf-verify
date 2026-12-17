"""The organization's own source register: a CSV with id, title, path, type."""

from __future__ import annotations

from csf_verify.loaders import InputFile
from csf_verify.loaders.tabular import TableError, read_grids
from csf_verify.models import RegisterEntry

REQUIRED = ("id", "title", "path")


def load_register(file: InputFile) -> list[RegisterEntry]:
    grid = next(iter(read_grids(file).values()), [])
    if not any(
        any(row) for row in grid
    ):  # an empty file would make every citation look unregistered
        raise TableError(
            f"{file.name}: the source register is empty (needs columns id, title, path)"
        )
    header = [h.strip().lower() for h in grid[0]]
    missing = [c for c in REQUIRED if c not in header]
    if missing:
        raise TableError(f"{file.name}: source register needs columns {', '.join(missing)}")
    idx = {name: header.index(name) for name in header}
    entries: list[RegisterEntry] = []
    for n, row in enumerate(grid[1:], start=2):

        def get(col: str, row: list[str] = row) -> str:
            i = idx.get(col)
            return row[i] if i is not None and i < len(row) else ""

        if not get("id"):
            continue
        entries.append(
            RegisterEntry(
                id=get("id"), title=get("title"), path=get("path"), type=get("type"), row=n
            )
        )
    return entries
