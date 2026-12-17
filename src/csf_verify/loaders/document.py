"""Load a written analysis (Use Case 1): a Word (.docx) or Markdown report.

The report is read as a flat list of blocks (headings, paragraphs and tables) and then cut into
the sections the profile names. Inside the evaluation section, each CSF Category gets one row:
the subsection that starts with a heading (or a short line) naming the Category ID. The line
that starts with the status label (``Status: Partial``) fills the status column (``S``) and the
rest of the subsection fills the evidence column (``E``). The first table in the matrix section
whose rows name Category IDs becomes ``Analysis.matrix``.

Locations: ``Row.row`` is the paragraph number in a .docx file (tables count as one paragraph
each, rows numbered after it) and the line number in a Markdown file.
"""

from __future__ import annotations

import io
import re
from dataclasses import dataclass, field

from csf_verify.loaders import InputFile
from csf_verify.models import Analysis, AnalysisFormat, Row, Section
from csf_verify.profiles import LayoutSpec

PSEUDO = 9  # level of a bold line or short ID line acting as a heading
CATEGORY = re.compile(
    r"\b([A-Z]{2}\.[A-Z]{2})\b(?![-\u2010-\u2014\u2212]\d)"
)  # not GV.OC-01 or GV.OC–01
NUMBERING = re.compile(
    r"^\s*(?:(?:section|part|appendix)\s+(?:[0-9]+(?:\.[0-9]+)*|[A-Z])\b[.):]?"
    r"|[0-9]{1,2}(?:\.[0-9]{1,3})*[.):]?(?=\s)|[0-9]{1,2}(?:\.[0-9]{1,3})*[.):]"
    r"|[A-Z][.)](?=\s))"
    r"\s*[—–\-:]?\s*",
    re.IGNORECASE,
)
STATUS_CELL, EVIDENCE_CELL = "S", "E"


class DocumentError(ValueError):
    """The file is not a readable report."""


@dataclass
class Block:
    kind: str  # heading | para | table
    text: str
    number: int
    level: int = 0
    rows: list[list[str]] = field(default_factory=list)


def _norm(text: str) -> str:
    return re.sub(r"[^a-z0-9]+", " ", text.lower()).strip()


def _heading_name(text: str) -> str:
    """Heading text without its numbering ("3.", "Section 4 -", "Appendix A:")."""
    return NUMBERING.sub("", text, count=1).strip() or text.strip()


# --- reading ----------------------------------------------------------------------------------


def _docx_level(paragraph: object) -> int | None:
    style = getattr(getattr(paragraph, "style", None), "name", "") or ""
    m = re.fullmatch(r"(?i)heading\s*([1-9])", style.strip())
    if m:
        return int(m.group(1))
    if style.strip().lower() == "title":
        return 1
    ppr = getattr(getattr(paragraph, "_p", None), "pPr", None)
    if ppr is not None:
        for el in ppr.iterchildren():
            if el.tag.endswith("}outlineLvl"):
                val = next((v for k, v in el.attrib.items() if k.endswith("}val")), None)
                if val is not None and val.isdigit() and int(val) < 9:
                    return int(val) + 1
    return None


def _short(text: str) -> bool:
    return len(text.split()) <= 15 and not text.rstrip().endswith((".", ";", ","))


def read_docx(data: bytes) -> list[Block]:
    try:
        import docx
        from docx.table import Table
        from docx.text.paragraph import Paragraph

        document = docx.Document(io.BytesIO(data))
    except Exception as exc:  # python-docx raises several types for a damaged file
        raise DocumentError(f"not a readable Word file ({exc.__class__.__name__})") from exc
    blocks: list[Block] = []
    number = 0
    for child in document.element.body.iterchildren():
        tag = child.tag.rsplit("}", 1)[-1]
        if tag == "p":
            number += 1
            p = Paragraph(child, document)
            text = " ".join(p.text.split())
            if not text:
                continue
            level = _docx_level(p)
            runs = [r for r in p.runs if r.text.strip()]
            if level is not None:
                blocks.append(Block("heading", text, number, level))
            elif runs and all(r.bold for r in runs) and _short(text):
                blocks.append(Block("heading", text, number, PSEUDO))
            else:
                blocks.append(Block("para", text, number))
        elif tag == "tbl":
            number += 1
            table = Table(child, document)
            rows = [[" ".join(c.text.split()) for c in r.cells] for r in table.rows]
            text = "\n".join(" | ".join(c for c in r if c) for r in rows)
            blocks.append(Block("table", text, number, rows=rows))
            number += len(rows)
    return blocks


_MD_INLINE = re.compile(r"(\*\*|__|`)")


def _md_text(line: str, heading: bool = False) -> str:
    text = _MD_INLINE.sub("", line.strip())
    if not heading:  # drop a list marker; a heading keeps its numbering
        text = re.sub(r"^\s*(?:[-*+]|\d+[.)])\s+(?=\S)", "", text)
    return " ".join(text.split())


def read_markdown(data: bytes) -> list[Block]:
    lines = data.decode("utf-8-sig", errors="replace").splitlines()
    blocks: list[Block] = []
    table: Block | None = None
    for n, line in enumerate(lines, 1):
        stripped = line.strip()
        if stripped.startswith("|"):
            cells = [_md_text(c) for c in stripped.strip("|").split("|")]
            if all(re.fullmatch(r":?-{2,}:?", c.replace(" ", "")) for c in cells if c):
                continue  # header separator
            if table is None:
                table = Block("table", "", n)
                blocks.append(table)
            table.rows.append(cells)
            table.text = "\n".join(" | ".join(c for c in r if c) for r in table.rows)
            continue
        table = None
        if not stripped:
            continue
        m = re.match(r"^\s{0,3}(#{1,6})\s+(.*?)\s*#*\s*$", line)
        if m:
            blocks.append(Block("heading", _md_text(m.group(2), True), n, len(m.group(1))))
        elif re.fullmatch(r"(\*\*|__)[^*_]+\1:?", stripped) and _short(stripped):
            blocks.append(Block("heading", _md_text(stripped, True), n, PSEUDO))
        else:
            blocks.append(Block("para", _md_text(line), n))
    return blocks


def read_blocks(file: InputFile) -> tuple[AnalysisFormat, list[Block]]:
    if file.suffix == ".docx":
        return "docx", read_docx(file.data)
    if file.suffix in (".md", ".markdown", ".txt"):
        return "markdown", read_markdown(file.data)
    raise DocumentError(
        f"{file.name}: unsupported report format {file.suffix!r} (use .docx or .md)"
    )


# --- sections ---------------------------------------------------------------------------------


@dataclass
class Span:
    heading: Block
    blocks: list[Block]


def _find_heading(blocks: list[Block], names: list[str]) -> int | None:
    wanted = [_norm(n) for n in names if _norm(n)]
    headings = [(i, _norm(_heading_name(b.text))) for i, b in enumerate(blocks)]
    headings = [(i, h) for i, h in headings if blocks[i].kind == "heading"]
    for i, h in headings:
        if h in wanted:
            return i
    for i, h in headings:
        if any(w in h for w in wanted):
            return i
    return None


def _span(blocks: list[Block], start: int) -> Span:
    head = blocks[start]
    end = start + 1
    while end < len(blocks):
        b = blocks[end]
        if (
            b.kind == "heading"
            and (b.level <= head.level)
            and not (b.level == PSEUDO and head.level < PSEUDO)
        ):
            break
        end += 1
    return Span(head, blocks[start + 1 : end])


def _text(blocks: list[Block]) -> str:
    return "\n".join(b.text for b in blocks)


# --- per-category rows ------------------------------------------------------------------------


def _subhead_id(b: Block) -> str | None:
    if b.kind == "heading":
        m = CATEGORY.search(b.text)
        return m.group(1) if m else None
    if b.kind == "para" and _short(b.text):
        m = CATEGORY.match(_heading_name(b.text)) or CATEGORY.match(b.text)
        if m and not re.search(r"(?i)\bstatus\b", b.text):
            return m.group(1)
    return None


def _category_name(text: str, outcome_id: str) -> str:
    rest = _heading_name(text.replace(outcome_id, " "))
    rest = re.sub(r"^[\s—–\-:()]+|[\s—–\-:()]+$", "", rest)
    return re.sub(r"\(\s*\)", "", rest).strip()


def _status_in(b: Block, label: str) -> tuple[str, str] | None:
    """(status, remainder) when the block states the status."""
    rx = re.compile(rf"^\W*{re.escape(label)}\W*[:—–\-]\s*(.*)$", re.IGNORECASE | re.DOTALL)
    if b.kind == "table":
        for r in b.rows:
            cells = [c for c in r if c]
            if len(cells) >= 2 and _norm(cells[0]) == _norm(label):
                return cells[1], ""
        return None
    m = rx.match(b.text)
    if not m:
        return None
    value = m.group(1).strip()
    return value, ""


def _rows_from(blocks: list[Block], sheet: str, label: str) -> list[Row]:
    rows: list[Row] = []
    current: tuple[Block, str, list[Block]] | None = None

    def close() -> None:
        if current is None:
            return
        head, oid, body = current
        status = ""
        evidence: list[str] = []
        for b in body:
            found = _status_in(b, label) if not status else None
            if found is not None:
                status = found[0]
                continue
            evidence.append(b.text)
        text = re.sub(r"(?i)^\W*supporting evidence\W*[:—–\-]?\s*", "", "\n".join(evidence))
        rows.append(
            Row(
                outcome_id=oid,
                outcome_text=_category_name(head.text, oid),
                sheet=sheet,
                row=head.number,
                cells={STATUS_CELL: status, EVIDENCE_CELL: text.strip()},
            )
        )

    for b in blocks:
        oid = _subhead_id(b)
        if oid is not None:
            close()
            current = (b, oid, [])
        elif current is not None:
            if b.kind == "heading" and b.level < current[0].level and b.level != PSEUDO:
                close()
                current = None
            else:
                current[2].append(b)
    close()
    return rows


def _matrix_rows(blocks: list[Block], sheet: str, label: str) -> list[Row] | None:
    for b in blocks:
        if b.kind != "table" or not b.rows:
            continue
        width = max(len(r) for r in b.rows)
        id_col = next(
            (c for c in range(width) if any(c < len(r) and CATEGORY.search(r[c]) for r in b.rows)),
            None,
        )
        if id_col is None:
            continue
        header = [_norm(c) for c in b.rows[0]]
        status_col = next((i for i, h in enumerate(header) if _norm(label) in h), id_col + 1)
        basis_col = next(
            (i for i, h in enumerate(header) if i not in (id_col, status_col) and "basis" in h),
            None,
        )
        out: list[Row] = []
        for i, r in enumerate(b.rows):
            m = CATEGORY.search(r[id_col]) if id_col < len(r) else None
            if not m:
                continue

            def get(col: int | None, r: list[str] = r) -> str:
                return r[col] if col is not None and col < len(r) else ""

            out.append(
                Row(
                    outcome_id=m.group(1),
                    outcome_text=_category_name(r[id_col], m.group(1)),
                    sheet=sheet,
                    row=b.number + i + 1 if b.number else i + 1,
                    cells={STATUS_CELL: get(status_col), EVIDENCE_CELL: get(basis_col)},
                )
            )
        return out
    return None


# --- assembly ---------------------------------------------------------------------------------


def load_document(file: InputFile, layout: LayoutSpec) -> Analysis:
    fmt, blocks = read_blocks(file)
    if not blocks:
        raise DocumentError(f"{file.name}: the report is empty")
    spans: dict[str, Span | None] = {}
    sections: dict[str, Section] = {}
    for key, spec in layout.sections.items():
        i = _find_heading(blocks, spec.names)
        span = _span(blocks, i) if i is not None else None
        spans[key] = span
        sections[key] = Section(
            name=key,
            sheet=span.heading.text if span else spec.names[0],
            present=span is not None,
            text=_text(span.blocks) if span else "",
        )

    evaluation = spans.get("evaluation")
    matrix_span = spans.get(layout.matrix) if layout.matrix else None
    if evaluation is not None:
        sheet = evaluation.heading.text
        rows = _rows_from(evaluation.blocks, sheet, layout.status_label)
    else:  # no evaluation heading: look for Category subsections anywhere but the matrix
        sheet = layout.sheet
        skip = {id(b) for b in matrix_span.blocks} if matrix_span else set()
        rows = _rows_from([b for b in blocks if id(b) not in skip], sheet, layout.status_label)

    matrix: list[Row] | None = None
    matrix_sheet: str | None = None
    if matrix_span is not None:
        matrix_sheet = matrix_span.heading.text
        matrix = _matrix_rows(matrix_span.blocks, matrix_sheet, layout.status_label)

    return Analysis(
        name=file.name,
        sha256=file.sha256,
        sheet=sheet,
        rows=rows,
        sections=sections,
        format=fmt,
        matrix=matrix,
        matrix_sheet=matrix_sheet,
    )
