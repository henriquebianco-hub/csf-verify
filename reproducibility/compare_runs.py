"""How much do repeated runs of the same model and setting agree? No AI is used.

    uv run python reproducibility/compare_runs.py            # print, and write results/
    uv run python reproducibility/compare_runs.py --runs DIR # another folder of runs

DIR holds <setting>/run-<n>/analysis-uc2.xlsx. Every pair of runs of one setting is compared:
- rating agreement: rows both runs rated (Strength, Partial, Gap, Undetermined, Not applicable)
  with the same rating, and Cohen's kappa, which takes out agreement expected by chance;
- identical cells: column G and H cells with exactly the same text;
- shared findings: findings (rule, row, column) both runs have, out of all either has.
"""

from __future__ import annotations

import argparse
import csv
import itertools
import re
from collections import Counter
from pathlib import Path

import openpyxl
from recheck import HERE, answers, findings

RATINGS = ("Strength", "Partial", "Gap", "Undetermined", "Not applicable")
SUBCATEGORY = re.compile(r"^(GV|ID|PR|DE|RS|RC)\.[A-Z]{2}-\d{2}$")
TOTAL = 106  # Subcategories in CSF 2.0


def cells(path: Path) -> dict[str, tuple[str, str]]:
    ws = openpyxl.load_workbook(path, read_only=True)["Current and Target Profile"]
    out = {}
    for row in ws.iter_rows(min_row=2, max_col=8, values_only=True):
        oid = str(row[0] or "").strip()
        if SUBCATEGORY.match(oid) and len(row) >= 8:
            out[oid] = (str(row[6] or "").strip(), str(row[7] or "").strip())
    return out


def rating(h: str) -> str:
    text = re.sub(r"^H\s*:\s*", "", h)  # some models copy the column label into the cell
    return next((r for r in RATINGS if text.lower().startswith(r.lower())), "none")


def kappa(pairs: list[tuple[str, str]]) -> float | None:
    n = len(pairs)
    if not n:
        return None
    observed = sum(a == b for a, b in pairs) / n
    left, right = Counter(a for a, _ in pairs), Counter(b for _, b in pairs)
    chance = sum(left[r] * right[r] for r in left) / n**2
    return None if chance == 1 else (observed - chance) / (1 - chance)


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--runs", type=Path, help="folder of runs (default: every saved answer)")
    a = ap.parse_args()
    files = answers()
    if a.runs:
        files = {
            f"{p.parent.parent.name}/{p.parent.name}": p
            for p in sorted(a.runs.glob("*/run-*/analysis-uc2.xlsx"))
        }

    runs, groups = [], {}
    for name, path in files.items():
        setting, run = name.split("/")
        c = cells(path)
        f = {
            (x["rule_id"], x["location"]["outcome_id"], x["location"]["column"])
            for x in findings(path)
        }
        count = Counter(rating(h) for _, h in c.values())
        runs.append(
            {
                "setting": setting,
                "run": run,
                "rows": len(c),
                "of": TOTAL,
                **{r: count[r] for r in (*RATINGS, "none")},
                "findings": len(findings(path)),
            }
        )
        groups.setdefault(setting, []).append((run, c, f))

    pairs = []
    for setting, members in groups.items():
        for (r1, c1, f1), (r2, c2, f2) in itertools.combinations(members, 2):
            both = sorted(set(c1) & set(c2))
            rated = [(rating(c1[o][1]), rating(c2[o][1])) for o in both]
            k = kappa(rated)
            same = sum(c1[o][i] == c2[o][i] for o in both for i in (0, 1))
            pairs.append(
                {
                    "setting": setting,
                    "runs": f"{r1} and {r2}",
                    "rows in both": len(both),
                    "same rating": sum(x == y for x, y in rated),
                    "kappa": "" if k is None else f"{k:.2f}",
                    "identical cells": same,
                    "of cells": 2 * len(both),
                    "shared findings": len(f1 & f2),
                    "of findings": len(f1 | f2),
                }
            )

    for title, table in (("runs", runs), ("pairs", pairs)):
        print(f"\n{title}")
        for row in table:
            print("  " + ", ".join(f"{k}: {v}" for k, v in row.items()))
        if table and not a.runs:
            with (HERE / "results" / f"{title}.csv").open("w", newline="", encoding="utf-8") as fh:
                w = csv.DictWriter(fh, table[0], lineterminator="\n")
                w.writeheader()
                w.writerows(table)


if __name__ == "__main__":
    main()
