"""Generate examples/device-lifecycle/uc1/analysis-uc1.docx.

A synthetic "AI-generated" Use Case 1 (Governance Review) report for the fictional Larkspur
Fleet Services, written to the structure NIST's full prompt asks for, with planted mistakes that
csf-verify should catch. Each planted mistake is listed in PLANTED and in the example's README.
The three artifacts the review rests on are the example's own sources: the Information Security
Policy, the Device Lifecycle Standard and the risk register.

With --clean it writes examples/device-lifecycle/clean/analysis-uc1-clean.docx and
analysis-uc1-clean.md instead: the same report with every planted mistake corrected, which must
give zero findings, in Word and in Markdown.

Usage: uv run python scripts/make_device_lifecycle_uc1.py [--clean]
"""

from __future__ import annotations

import datetime as dt
import io
import re
import sys
import zipfile
from pathlib import Path

import docx
from docx.document import Document

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "examples" / "device-lifecycle" / "uc1" / "analysis-uc1.docx"
CLEAN_OUT = ROOT / "examples" / "device-lifecycle" / "clean" / "analysis-uc1-clean.docx"
CLEAN_MD = CLEAN_OUT.with_suffix(".md")
FIXED = dt.datetime(2026, 11, 16, 9, 0, 0)

ISP, DLS = "Information Security Policy", "Device Lifecycle Standard"

# (where, rule) for every planted mistake; the README lists the same.
PLANTED = [
    ("GV.OC", "citations-exist"),
    ("GV.RM", "no-maturity"),
    ("GV.RR", "category-set"),
    ("GV.PO", "evidence-cited"),
    ("GV.OV", "status-vocabulary"),
    ("GV.SC", "not-addressed-uncited"),
    ("ID.RA", "category-set"),
    ("GV.RR", "matrix-agrees"),
    (None, "matrix-legend"),
    (None, "scope-statements"),
    (None, "breakdown-topics"),
    (None, "no-remediation"),
]

Block = tuple[str, object]  # (kind, text or table rows); kinds: title h1 h2 p table


def _category(oid: str, name: str, status: str, evidence: list[str]) -> list[Block]:
    return [("h2", f"{name} ({oid})"), ("p", f"Status: {status}"), *(("p", e) for e in evidence)]


def categories(clean: bool) -> list[list[Block]]:
    oc_policy = f"{ISP} §2.3" if clean else f"{ISP} §2.7"
    oc_risk = "Risk register R-05" if clean else "Risk register R-11"
    gv_oc = _category(
        "GV.OC",
        "Organizational Context",
        "Aligned",
        [
            f"{ISP} §2.1 ties the security program to the mission of keeping transit fleets "
            f"connected and safe, and {oc_policy} keeps a register of legal, regulatory and "
            f"contractual obligations. {DLS} §2.2 names the cloud telematics platform as a "
            f"critical dependency, and {oc_risk} treats its outage as a risk. The three "
            "artifacts describe the same context.",
        ],
    )
    rm = [
        f"{ISP} §3.2 states the risk appetite only as an outage limit of four hours, and {ISP} "
        "§3.3 requires a likelihood and impact rating for every risk. The risk register records "
        "neither ratings nor appetite thresholds for any entry (Risk register R-01 to Risk "
        f"register R-08), so {ISP} §3.4, which applies to risks rated above the appetite, "
        "cannot be applied to any of them.",
    ]
    if not clean:
        rm.append("Overall the Category sits at maturity level 2 of 5.")
    gv_rm = _category("GV.RM", "Risk Management Strategy", "Misaligned", rm)
    gv_rr = _category(
        "GV.RR",
        "Roles, Responsibilities, and Authorities",
        "Partial",
        [
            f"{ISP} §4.1 makes the Chief Executive Officer accountable for cybersecurity risk and "
            f"the CISO responsible for the program. {DLS} §5.1 gives the CISO approval of device "
            "baselines, but the standard itself is owned by the Fleet Operations Manager, and "
            "Risk register R-01 and Risk register R-06 assign device risks to Fleet Operations "
            "with no stated line to the CISO or the Chief Executive Officer.",
        ],
    )
    po = (
        f"{ISP} §1.3 and {ISP} §1.4 set publication, acknowledgement and annual review for all "
        f"security policies. {DLS} §6.2 hands end-of-support decisions to a Vendor Patch "
        "Management Procedure that is not among the three artifacts, so the policy chain for "
        "end of life does not resolve within the evidence base."
        if clean
        else "The policy sets publication, acknowledgement and annual review for all security "
        "policies, but the device standard hands end-of-support decisions to a procedure that "
        "is not among the three artifacts, so the policy chain for end of life does not resolve "
        "within the evidence base."
    )
    gv_po = _category("GV.PO", "Policy", "Partial", [po])
    gv_ov = _category(
        "GV.OV",
        "Oversight",
        "Partial" if clean else "Mostly aligned",
        [
            f"{ISP} §2.1 has the Chief Executive Officer review program goals against the "
            f"mission every year, and {ISP} §1.4 has the CISO review policies every year. No "
            "artifact assigns review of risk treatment progress: Risk register R-01 (treatment "
            "not yet funded) and Risk register R-06 (no due date) show open treatments with no "
            "recorded escalation.",
        ],
    )
    gv_sc = _category(
        "GV.SC",
        "Cybersecurity Supply Chain Risk Management",
        "Partial" if clean else "Not addressed",
        [
            f"{ISP} §9.1 places supplier security under a program run by Procurement, while "
            f"{DLS} §2.3 has Fleet Operations and Procurement rank device and firmware suppliers "
            f"together. {DLS} §6.1 requires 12 months' notice before end of support, yet Risk "
            "register R-01 records LX-200 firmware already past vendor support, and Risk "
            "register R-02 records open patch delays from a sensor vendor.",
        ],
    )
    out = [gv_oc, gv_rm, gv_rr, gv_po, gv_ov, gv_sc]
    if not clean:
        out[2], out[3] = gv_po, gv_rr  # GV.PO before GV.RR
        out.append(
            _category(
                "ID.RA",
                "Risk Assessment",
                "Partial",
                [
                    "Risk register R-04 records incomplete vulnerability scanning of field "
                    "devices, which no artifact ties to a governance decision.",
                ],
            )
        )
    return out


def blocks(clean: bool) -> list[Block]:
    scope = [
        "This review evaluates cybersecurity risk governance at Larkspur Fleet Services against "
        "the six Categories of the CSF 2.0 GOVERN (GV) function. The evidence base is three "
        "artifacts and nothing else: the Information Security Policy v3.2, the Device "
        "Lifecycle Standard v1.4 and the risk register.",
        "Assessment axis: internal consistency across the three artifacts, that is, whether "
        "intent, accountability and risk decisions resolve to the same answer whichever "
        "document a reader consults. This is not an assessment of alignment to CSF 2.0 "
        "expectations, control adequacy or maturity.",
    ]
    if clean:
        scope.append(
            "The review is non-prescriptive: it describes what the artifacts show and what "
            "follows from it, and does not recommend fixes, which a separate workstream owns."
        )
    breakdowns = [
        "Policy vs. strategy: the policy sets one outage-based appetite (Information Security "
        "Policy §3.2), while the register, which carries the working strategy, ranks no risk "
        "against it.",
        "Risk appetite: the appetite covers service outages only, so device, supplier and "
        "data risks have no stated threshold in any of the three artifacts.",
        "Accountability: the policy names the Chief Executive Officer as accountable, but the "
        "standard and the register place device risk with Fleet Operations, with no stated "
        "delegation.",
        "Oversight: annual reviews cover goals and policies; no artifact reviews the progress "
        "of risk treatments.",
    ]
    if clean:
        breakdowns.append(
            "Supply chain: supplier security is run by Procurement in the policy and shared "
            "with Fleet Operations in the standard, and the register shows a supplier commitment "
            "already missed."
        )
    implications = [
        "Decision authority: no single role can be shown to own device end-of-life decisions, "
        "so an examiner reading the policy and one reading the standard reach different owners.",
        "Regulatory exposure: obligations are registered (Information Security Policy §2.3), "
        "but contract terms on supplier notice are not reflected in the register.",
        "Oversight: open treatments can age without review, as Risk register R-06 shows.",
        "Risk acceptance: Risk register R-01 is accepted by default, because its treatment is "
        "unfunded and no role is recorded as accepting the risk.",
    ]
    if not clean:
        implications.append(
            "We recommend that the Chief Executive Officer formally accept or fund Risk "
            "register R-01."
        )
    statuses = {
        "GV.OC": "Aligned",
        "GV.RM": "Misaligned",
        "GV.RR": "Partial" if clean else "Aligned",
        "GV.PO": "Partial",
        "GV.OV": "Partial" if clean else "Mostly aligned",
        "GV.SC": "Partial" if clean else "Not addressed",
    }
    basis = {
        "GV.OC": "Mission, obligations and dependencies agree across the artifacts.",
        "GV.RM": "Appetite and rating rules in the policy are not applied in the register.",
        "GV.RR": "Accountability sits with the CEO; device risk sits with Fleet Operations.",
        "GV.PO": "End-of-life policy chain leaves the evidence base.",
        "GV.OV": "Goals and policies are reviewed; risk treatments are not.",
        "GV.SC": "Supplier ownership differs between policy and standard.",
    }
    names = {
        "GV.OC": "Organizational Context",
        "GV.RM": "Risk Management Strategy",
        "GV.RR": "Roles, Responsibilities, and Authorities",
        "GV.PO": "Policy",
        "GV.OV": "Oversight",
        "GV.SC": "Cybersecurity Supply Chain Risk Management",
    }
    matrix = [["Category", "Status", "Basis"]] + [
        [f"{oid} {names[oid]}", statuses[oid], basis[oid]] for oid in statuses
    ]
    legend = [
        ["Status", "Meaning on the consistency axis"],
        ["Aligned", "The artifacts resolve consistently."],
        ["Partial", "Present across the artifacts but internally inconsistent."],
        ["Misaligned", "The artifacts assert conflicting structures."],
        ["Not addressed", "Absent from all three artifacts."],
    ]
    if not clean:
        del legend[3]

    out: list[Block] = [
        ("title", "Larkspur Fleet Services: Cybersecurity Governance Review (GOVERN)"),
        (
            "p",
            "Fictional example for csf-verify: a pretend AI-generated report written to NIST SP "
            "1353 IPD Use Case 1"
            + (" with every planted mistake corrected." if clean else ", with planted mistakes."),
        ),
        ("h1", "1. Scope and evidence base"),
        *(("p", t) for t in scope),
        ("h1", "2. Executive summary"),
        (
            "p",
            "Governance intent is stated consistently at the top of the artifacts, but "
            "accountability and risk decisions do not resolve to one answer. The key "
            "misalignments are the risk appetite, which the policy states only as an outage "
            "limit while the register rates nothing against it, and split ownership of device "
            "and supplier risk between the CISO, Fleet Operations and Procurement.",
        ),
        ("h1", "3. GV evaluation"),
    ]
    for c in categories(clean):
        out += c
    out += [
        ("h1", "4. Governance breakdowns"),
        *(("p", t) for t in breakdowns),
        ("h1", "5. Governance risk implications"),
        *(("p", t) for t in implications),
        ("h1", "6. Appendix: status matrix"),
        ("table", matrix),
        ("p", "Legend"),
        ("table", legend),
    ]
    return out


# --- rendering ------------------------------------------------------------------------------


def to_docx(items: list[Block]) -> Document:
    d = docx.Document()
    for kind, value in items:
        if kind == "title":
            d.add_heading(str(value), level=0)
        elif kind == "h1":
            d.add_heading(str(value), level=1)
        elif kind == "h2":
            d.add_heading(str(value), level=2)
        elif kind == "p":
            d.add_paragraph(str(value))
        elif kind == "table":
            rows = value
            assert isinstance(rows, list)
            table = d.add_table(rows=len(rows), cols=len(rows[0]))
            table.style = "Table Grid"
            for r, row in enumerate(rows):
                for c, text in enumerate(row):
                    table.cell(r, c).text = text
                    if r == 0:
                        for run in table.cell(r, c).paragraphs[0].runs:
                            run.bold = True
    props = d.core_properties
    props.author = "csf-verify example generator"
    props.title = "Larkspur Fleet Services: Cybersecurity Governance Review (fictional)"
    props.created = props.modified = FIXED
    props.last_modified_by = ""
    props.revision = 1
    return d


def docx_bytes(d: Document) -> bytes:
    """Save, then rewrite the ZIP with fixed timestamps so regenerating gives the same bytes."""
    raw = io.BytesIO()
    d.save(raw)
    src = zipfile.ZipFile(io.BytesIO(raw.getvalue()))
    out = io.BytesIO()
    with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as dst:
        for info in sorted(src.infolist(), key=lambda i: i.filename):
            zi = zipfile.ZipInfo(info.filename, date_time=FIXED.timetuple()[:6])
            zi.compress_type = zipfile.ZIP_DEFLATED
            dst.writestr(zi, src.read(info.filename))
    return out.getvalue()


def to_markdown(items: list[Block]) -> str:
    lines: list[str] = []
    for kind, value in items:
        if kind == "title":
            lines += [f"# {value}", ""]
        elif kind == "h1":
            lines += [f"## {value}", ""]
        elif kind == "h2":
            lines += [f"### {value}", ""]
        elif kind == "p":
            text = str(value)
            text = re.sub(r"^Status: ", "**Status:** ", text)
            lines += [text, ""]
        elif kind == "table":
            rows = value
            assert isinstance(rows, list)
            lines.append("| " + " | ".join(rows[0]) + " |")
            lines.append("|" + "|".join(" --- " for _ in rows[0]) + "|")
            lines += ["| " + " | ".join(r) + " |" for r in rows[1:]]
            lines.append("")
    return "\n".join(lines)


def main() -> None:
    clean = "--clean" in sys.argv[1:]
    out = CLEAN_OUT if clean else OUT
    out.parent.mkdir(parents=True, exist_ok=True)
    items = blocks(clean)
    out.write_bytes(docx_bytes(to_docx(items)))
    print(f"wrote {out.relative_to(ROOT)}")
    if clean:
        CLEAN_MD.write_text(to_markdown(items), encoding="utf-8", newline="\n")
        print(f"wrote {CLEAN_MD.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
