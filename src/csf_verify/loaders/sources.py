"""Organization source documents: Markdown, TXT, CSV, XLSX, DOCX and PDF text."""

from __future__ import annotations

import io
import re

from csf_verify.loaders import InputFile
from csf_verify.models import Source

READABLE = (".md", ".txt", ".markdown", ".csv", ".xlsx", ".xlsm", ".docx", ".pdf")


class SourceError(ValueError):
    """A source document is damaged or is not what its extension says."""


def extract_text(file: InputFile) -> str:
    """The text of a source document; "" for a format csf-verify does not read."""
    if file.suffix not in READABLE:
        return ""
    try:
        return _extract(file)
    except SourceError:
        raise
    except Exception as exc:  # python-docx, pypdf and openpyxl raise many unrelated types
        kind = {".docx": "Word", ".pdf": "PDF"}.get(file.suffix, "Excel")
        raise SourceError(
            f"{file.name}: not a readable {kind} file ({exc.__class__.__name__}). Open it and "
            "save it again, or remove it from the sources."
        ) from exc


def unread_notices(files: list[InputFile], sources: list[Source]) -> list[str]:
    """One notice per source csf-verify could not take text from, since every citation to such a
    file would otherwise read as missing from the sources."""
    texts = {s.id: s.text for s in sources}
    out: list[str] = []
    for f in files:
        if f.suffix not in READABLE:
            out.append(
                f"Source {f.name} was not read: csf-verify reads .md, .txt, .csv, .xlsx, .docx "
                "and .pdf files. Citations found only in it are reported as missing."
            )
        elif not re.sub(r"\[page \d+\]", "", texts.get(f.name, "")).strip():
            out.append(
                f"No text was found in source {f.name} (for example a scanned PDF or an empty "
                "file). Citations found only in it are reported as missing."
            )
    return out


def _extract(file: InputFile) -> str:
    suffix = file.suffix
    if suffix in (".md", ".txt", ".markdown", ".csv"):
        return file.data.decode("utf-8-sig", errors="replace")
    if suffix in (".xlsx", ".xlsm"):
        from csf_verify.loaders.tabular import read_grids

        return "\n".join(
            " | ".join(v for v in row if v) for grid in read_grids(file).values() for row in grid
        )
    if suffix == ".docx":
        import docx  # python-docx

        document = docx.Document(io.BytesIO(file.data))
        parts = [p.text for p in document.paragraphs]
        for table in document.tables:
            for row in table.rows:
                parts.append(" | ".join(c.text for c in row.cells))
        return "\n".join(parts)
    if suffix == ".pdf":
        from pypdf import PdfReader

        reader = PdfReader(io.BytesIO(file.data))
        return "\n".join(
            f"[page {n}]\n{page.extract_text() or ''}" for n, page in enumerate(reader.pages, 1)
        )
    return ""


def load_sources(files: list[InputFile]) -> list[Source]:
    """Sources keyed by file name. The register links IDs to these names."""
    return [
        Source(id=f.name, title=f.stem, path=f.name, text=extract_text(f))
        for f in sorted(files, key=lambda f: f.name)
    ]
