"""Build the vendored NIST Privacy Framework 1.0 Core snapshot from NIST's official export.

The source is the JSON export of the Privacy Framework 1.0 dataset (``PF_1_0_0``) in NIST's
Cybersecurity and Privacy Reference Tool (CPRT), pinned in reference/nist-privacy-framework-1.0/
(see that folder's README). It holds the Privacy Framework Core: 5 Functions, 18 Categories and
100 Subcategories, with their outcome text, in NIST's sort order.

Some CSF 2.0 Community Profiles (the Genomic Data profile, NIST IR 8467) select Privacy Framework
outcomes such as ID.IM-P1 beside CSF outcomes; this snapshot lets csf-verify check those IDs and
their text like CSF outcomes.

Usage: uv run python scripts/build_privacy_framework.py
"""

from __future__ import annotations

import hashlib
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
EXPORT = ROOT / "reference" / "nist-privacy-framework-1.0" / "pf-1.0-cprt-export.json"
OUT = ROOT / "src" / "csf_verify" / "core" / "data" / "privacy-framework-1.0.json"
URL = (
    "https://csrc.nist.gov/extensions/nudp/services/json/nudp/framework/version/pf_1_0_0"
    "/export/json?element=all"
)
LEVELS = ("function", "category", "subcategory")
# Privacy Framework identifiers end in "-P": Functions "ID-P", Categories "ID.IM-P",
# Subcategories "ID.IM-P1". Checked below against every identifier in the export.
ID_PATTERN = r"[A-Z]{2}-P|[A-Z]{2}\.[A-Z]{2}-P\d*"


def clean(text: str) -> str:
    return " ".join(text.split())


def main() -> None:
    data = EXPORT.read_bytes()
    raw = json.loads(data.decode("utf-8"))["response"]["elements"]
    sort_key = {
        e["element_identifier"][2:]: e["title"]
        for e in raw["elements"]
        if e["element_type"] == "sort"
    }
    items = [e for e in raw["elements"] if e["element_type"] in LEVELS]
    items.sort(key=lambda e: sort_key[e["element_identifier"]])
    elements = []
    for e in items:
        ident = e["element_identifier"]
        if not re.fullmatch(ID_PATTERN, ident):
            raise SystemExit(f"{ident} does not match the Privacy Framework ID pattern")
        element = {"id": ident, "level": e["element_type"], "text": clean(e["text"])}
        if e["title"]:
            title = clean(e["title"])
            # "IDENTIFY-P" -> "Identify-P"
            element["name"] = (
                title[:-2].capitalize() + "-P" if e["element_type"] == "function" else title
            )
        elements.append(element)

    document = raw["documents"][0]
    snapshot = {
        "framework": "NIST Privacy Framework",
        "label": "Privacy Framework 1.0",
        "version": "1.0",
        "id_pattern": ID_PATTERN,
        "source": {
            "document": "NIST Privacy Framework Reference Tool (CPRT) export of PF_1_0_0",
            "publication": document["website"],
            "file": EXPORT.name,
            "sha256": hashlib.sha256(data).hexdigest(),
            "url": URL,
            "retrieved": "2026-12-19",
        },
        "elements": elements,
    }
    OUT.write_text(
        json.dumps(snapshot, indent=2, ensure_ascii=False, sort_keys=True) + "\n", encoding="utf-8"
    )
    counts = {lvl: sum(1 for e in elements if e["level"] == lvl) for lvl in LEVELS}
    print(f"wrote {OUT.relative_to(ROOT)}: {counts}")


if __name__ == "__main__":
    main()
