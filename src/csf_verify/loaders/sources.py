"""Organization source documents: Markdown, TXT, CSV, XLSX, DOCX and PDF text."""

from __future__ import annotations

import io

from csf_verify.loaders import InputFile
from csf_verify.models import Source


def extract_text(file: InputFile) -> str:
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
