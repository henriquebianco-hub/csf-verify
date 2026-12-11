"""Build the vendored CSF 2.0 Core snapshot from NIST's official CSF 2.0 Reference Tool export.

The source is the JSON export of the CSF 2.0 dataset in NIST's Cybersecurity and Privacy
Reference Tool (CPRT), pinned in reference/nist-csf-2.0/ (see that folder's README). It holds the
Core (Functions, Categories, Subcategories, in NIST's sort order) and the CSF 1.1 elements that
CSF 2.0 withdrew, each with NIST's reason ("Incorporated into ..." or "Moved to ..."). The
snapshot keeps both, so csf-verify can say where an outdated identifier went.

Usage: uv run python scripts/build_core.py
"""

from __future__ import annotations

import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
EXPORT = ROOT / "reference" / "nist-csf-2.0" / "csf-2.0-cprt-export.json"
OUT = ROOT / "src" / "csf_verify" / "core" / "data" / "csf-2.0.json"
URL = (
    "https://csrc.nist.gov/extensions/nudp/services/json/nudp/framework/version/csf_2_0_0"
    "/export/json?element=all"
)
LEVELS = ("function", "category", "subcategory")

# Category order of the CSF 2.0 Core as printed in CSWP 29 (Appendix A) and in NIST's
# Organizational Profile Template v1.0, which analyses follow. The CPRT export's sort keys agree
# except in Detect, where they put DE.AE before DE.CM.
CATEGORY_ORDER = [
    "GV.OC", "GV.RM", "GV.RR", "GV.PO", "GV.OV", "GV.SC",
    "ID.AM", "ID.RA", "ID.IM",
    "PR.AA", "PR.AT", "PR.DS", "PR.PS", "PR.IR",
    "DE.CM", "DE.AE",
    "RS.MA", "RS.AN", "RS.CO", "RS.MI",
    "RC.RP", "RC.CO",
]  # fmt: skip


def clean(text: str) -> str:
    return " ".join(text.split())


def main() -> None:
    data = EXPORT.read_bytes()
    raw = json.loads(data.decode("utf-8"))["response"]["elements"]
    by_id = {e["element_identifier"]: e for e in raw["elements"]}
    sort_key = {
        e["element_identifier"][2:]: e["title"]
        for e in raw["elements"]
        if e["element_type"] == "sort"
    }
    targets: dict[str, dict[str, list[str]]] = {}
    for rel in raw["relationships"]:
        kind = rel["relationship_identifier"]
        if kind in ("incorporated_into", "moved_to"):
            source = rel["source_element_identifier"].removeprefix("WR-")
            targets.setdefault(source, {}).setdefault(kind, []).append(
                rel["dest_element_identifier"]
            )

    def order(e: dict[str, str]) -> tuple[int, str]:
        ident = e["element_identifier"]
        category = ident[:5]
        rank = CATEGORY_ORDER.index(category) if category in CATEGORY_ORDER else len(CATEGORY_ORDER)
        if e["element_type"] == "function":
            # A Function comes just before its first Category.
            firsts = [i for i, c in enumerate(CATEGORY_ORDER) if c.startswith(ident)]
            return (firsts[0] if firsts else rank, "")
        return (rank, sort_key[ident])

    core_items = [e for e in raw["elements"] if e["element_type"] in LEVELS]
    core_items.sort(key=lambda e: sort_key[e["element_identifier"]])
    current = sorted(
        (e for e in core_items if f"WR-{e['element_identifier']}" not in by_id), key=order
    )
    core_items = current + [e for e in core_items if f"WR-{e['element_identifier']}" in by_id]
    elements = []
    withdrawn = []
    for e in core_items:
        ident = e["element_identifier"]
        reason = by_id.get(f"WR-{ident}")
        if reason is not None:
            moved = targets.get(ident, {})
            withdrawn.append(
                {
                    "id": ident,
                    "level": e["element_type"],
                    "text": clean(e["text"]),
                    "reason": clean(reason["text"]),
                    "incorporated_into": sorted(moved.get("incorporated_into", [])),
                    "moved_to": sorted(moved.get("moved_to", [])),
                }
            )
            continue
        element = {"id": ident, "level": e["element_type"], "text": clean(e["text"])}
        if e["title"]:
            title = clean(e["title"])
            element["name"] = title.title() if e["element_type"] == "function" else title
        elements.append(element)

    document = raw["documents"][0]
    snapshot = {
        "framework": "NIST Cybersecurity Framework (CSF)",
        "version": "2.0",
        "source": {
            "document": "NIST CSF 2.0 Reference Tool (CPRT) export of CSF_2_0_0",
            "publication": document["website"],
            "file": EXPORT.name,
            "sha256": hashlib.sha256(data).hexdigest(),
            "url": URL,
            "retrieved": "2026-12-11",
        },
        "elements": elements,
        "withdrawn": withdrawn,
    }
    OUT.write_text(
        json.dumps(snapshot, indent=2, ensure_ascii=False, sort_keys=True) + "\n", encoding="utf-8"
    )
    counts = {lvl: sum(1 for e in elements if e["level"] == lvl) for lvl in LEVELS}
    print(f"wrote {OUT.relative_to(ROOT)}: {counts}, {len(withdrawn)} withdrawn")


if __name__ == "__main__":
    main()
