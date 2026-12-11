"""Build the vendored CSF 2.0 Core snapshot from NIST's Organizational Profile Template v1.0.

The CPRT JSON export URL is still an open item (see CLAUDE.md), so v0.1 takes the Core's
identifiers and outcome text from columns A and B of NIST's template, which ships in
reference/nist-sp1353-ipd/. The output records the template's SHA256 so the snapshot can be
traced to its source.

Where the template's wording differs from the CSF 2.0 itself (NIST CSWP 29, February 2024), the
CSWP 29 wording wins: CORRECTIONS lists those outcomes, and the snapshot records each one.

Usage: uv run python scripts/build_core_from_template.py
"""

from __future__ import annotations

import hashlib
import json
import re
from pathlib import Path

import openpyxl

ROOT = Path(__file__).resolve().parent.parent
TEMPLATE = (
    ROOT / "reference" / "nist-sp1353-ipd" / "CSF 2.0 Organizational Profile Template_v1.0.xlsx"
)
OUT = ROOT / "src" / "csf_verify" / "core" / "data" / "csf-2.0.json"

# Function names from the CSF 2.0 Core (the template's column A holds only the codes).
FUNCTION_NAMES = {
    "GV": "Govern",
    "ID": "Identify",
    "PR": "Protect",
    "DE": "Detect",
    "RS": "Respond",
    "RC": "Recover",
}

# Outcomes whose template text differs from NIST CSWP 29 (Appendix A), with the CSWP 29 text.
# GV.OC-04: the template drops "external" before "stakeholders".
CSWP29 = "NIST CSWP 29, The NIST Cybersecurity Framework (CSF) 2.0, February 26, 2024"
CORRECTIONS = {
    "GV.OC-04": (
        "Critical objectives, capabilities, and services that external stakeholders depend on or "
        "expect from the organization are understood and communicated"
    ),
}

LEVELS = [
    (re.compile(r"^[A-Z]{2}$"), "function"),
    (re.compile(r"^[A-Z]{2}\.[A-Z]{2}$"), "category"),
    (re.compile(r"^[A-Z]{2}\.[A-Z]{2}-\d{2}$"), "subcategory"),
]


def main() -> None:
    data = TEMPLATE.read_bytes()
    wb = openpyxl.load_workbook(TEMPLATE, read_only=True, data_only=True)
    ws = wb["Current and Target Profile"]
    elements = []
    for row in ws.iter_rows(min_row=2, max_col=2, values_only=True):
        ident, text = row
        if not ident:
            continue
        ident = str(ident).strip()
        level = next(name for rx, name in LEVELS if rx.match(ident))
        element = {"id": ident, "level": level, "text": " ".join(str(text).split())}
        if ident in CORRECTIONS:
            element["template_text"] = element["text"]
            element["text"] = CORRECTIONS[ident]
        if level == "function":
            element["name"] = FUNCTION_NAMES[ident]
        elements.append(element)
    snapshot = {
        "framework": "NIST Cybersecurity Framework (CSF)",
        "version": "2.0",
        "source": {
            "document": "NIST CSF 2.0 Organizational Profile Template v1.0, columns A-B",
            "file": TEMPLATE.name,
            "sha256": hashlib.sha256(data).hexdigest(),
            "url": "https://csrc.nist.gov/pubs/sp/1353/ipd",
            "note": "Fallback source until the CPRT JSON export URL is confirmed.",
            "corrections": {
                "document": CSWP29,
                "url": "https://doi.org/10.6028/NIST.CSWP.29",
                "ids": sorted(CORRECTIONS),
            },
        },
        "elements": elements,
    }
    OUT.write_text(
        json.dumps(snapshot, indent=2, ensure_ascii=False, sort_keys=True) + "\n", encoding="utf-8"
    )
    counts = {lvl: sum(1 for e in elements if e["level"] == lvl) for _, lvl in LEVELS}
    print(f"wrote {OUT.relative_to(ROOT)}: {counts}")


if __name__ == "__main__":
    main()
