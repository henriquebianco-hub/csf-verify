"""Check which CSF outcome identifiers NIST community profiles use, against csf-verify's Core.

Reproduces the record in docs/guide/community-profiles.md. Download each profile listed in
PROFILES into one folder (the file names are the keys), then run:

    uv run --with pypdf python scripts/review_community_profiles.py FOLDER

For each file it prints its SHA256 and counts the identifiers it mentions: CSF 2.0 Subcategories
and Categories that are in the Core, ones that CSF 2.0 withdrew (CSF 1.1 elements, with NIST's
reason), CSF 1.1 numbering (one digit, such as ID.AM-1), and anything else. A profile works with
csf-verify as it is when its tables use only identifiers in the Core.
"""

from __future__ import annotations

import hashlib
import re
import sys
from collections import Counter
from pathlib import Path

from csf_verify.core import CSF11_SUBCATEGORY_RE, load_core

PROFILES = {
    "ir8623.pdf": "https://nvlpubs.nist.gov/nistpubs/ir/2026/NIST.IR.8623.ipd.pdf",
    "ir8596.pdf": "https://nvlpubs.nist.gov/nistpubs/ir/2025/NIST.IR.8596.iprd.pdf",
    "ir8576.pdf": "https://nvlpubs.nist.gov/nistpubs/ir/2026/NIST.IR.8576.pdf",
    "ir8183r2.pdf": "https://nvlpubs.nist.gov/nistpubs/ir/2025/NIST.IR.8183r2.ipd.pdf",
    "ir8323r2.pdf": "https://nvlpubs.nist.gov/nistpubs/ir/2026/NIST.IR.8323r2.ipd.pdf",
    "sp800-61r3.pdf": "https://nvlpubs.nist.gov/nistpubs/SpecialPublications/NIST.SP.800-61r3.pdf",
    "ir8546.pdf": "https://nvlpubs.nist.gov/nistpubs/ir/2026/NIST.IR.8546.2pd.pdf",
    "ir8374r1.pdf": "https://nvlpubs.nist.gov/nistpubs/ir/2026/NIST.IR.8374r1.pdf",
    "ir8467.pdf": "https://nvlpubs.nist.gov/nistpubs/ir/2024/NIST.IR.8467.2pd.pdf",
    "doe-energy-cloud.xlsx": (
        "https://www.energy.gov/documents/"
        "energy-sector-cloud-cybersecurity-profile-spreadsheet-december-2026"
    ),
}

ID_RE = re.compile(r"(?<![A-Za-z.])((?:GV|ID|PR|DE|RS|RC)\.[A-Z]{2}(?:-\d{1,2})?)(?![\w-])")
# Privacy Framework identifiers end in -P1, -P2, ... (for example ID.IM-P1).
PF_RE = re.compile(r"(?<![A-Za-z.])((?:ID|GV|CT|CM|PR)-?P?\.[A-Z]{2}-P\d+)")


def text_of(path: Path) -> str:
    if path.suffix == ".pdf":
        from pypdf import PdfReader

        pages = PdfReader(path).pages
        return "\n".join(page.extract_text() or "" for page in pages)
    import openpyxl

    wb = openpyxl.load_workbook(path, read_only=True, data_only=True)
    cells = (c for ws in wb.worksheets for row in ws.iter_rows(values_only=True) for c in row)
    return "\n".join(str(c) for c in cells if c is not None)


def classify(text: str) -> Counter[str]:
    core = load_core()
    withdrawn = {w.id for w in core.withdrawn}
    found: Counter[str] = Counter()
    seen: dict[str, set[str]] = {}
    for oid in set(ID_RE.findall(text)):
        if core.get(oid) is not None:
            kind = "in Core"
        elif oid in withdrawn:
            kind = "withdrawn"
        elif CSF11_SUBCATEGORY_RE.fullmatch(oid):
            kind = "CSF 1.1 numbering"
        else:
            kind = "other"
        found[kind] += 1
        seen.setdefault(kind, set()).add(oid)
    found["Privacy Framework"] = len(set(PF_RE.findall(text)))
    subcats = {o for o in seen.get("in Core", set()) if "-" in o}
    found["Core subcategories"] = len(subcats)
    for kind in ("withdrawn", "CSF 1.1 numbering", "other"):
        if seen.get(kind):
            print(f"    {kind}: {', '.join(sorted(seen[kind])[:12])}")
    return found


def main() -> None:
    folder = Path(sys.argv[1])
    for name, url in PROFILES.items():
        path = folder / name
        if not path.exists():
            print(f"{name}: missing (download {url})")
            continue
        digest = hashlib.sha256(path.read_bytes()).hexdigest()
        print(f"{name} sha256 {digest}")
        counts = classify(text_of(path))
        print("    " + ", ".join(f"{k}: {v}" for k, v in counts.items()))


if __name__ == "__main__":
    main()
