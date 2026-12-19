"""Generate examples/device-lifecycle/uc3/analysis-uc3.xlsx.

A synthetic "AI-generated" Use Case 3 (Target State Profile) analysis for the fictional Larkspur
Fleet Services, laid out like NIST's CSF 2.0 Organizational Profile Template v1.0, with an
Assumptions & Evidence Gaps sheet and planted mistakes that csf-verify should catch. Each
planted mistake is listed in PLANTED and in the example's README.

With --clean it writes examples/device-lifecycle/clean/analysis-uc3-clean.xlsx instead: the same
analysis with every planted mistake corrected, which must give zero findings.

Either way it also writes examples/device-lifecycle/uc3/community-profile.xlsx: a fictional
community profile on NIST's draft CSF 2.0 Community Profile template (the copy pinned in
reference/nist-csf-2.0-community-profile/), which both analyses are checked against. Like NIST's
Genomic Data profile, it also selects a few NIST Privacy Framework 1.0 outcomes (rows added after
the template's 134 CSF rows), and the analyses carry rows for them after the CSF rows.

Usage: uv run python scripts/make_device_lifecycle_uc3.py [--clean]
"""

from __future__ import annotations

import datetime as dt
import re
import sys
from pathlib import Path

import openpyxl
from make_device_lifecycle_analysis import deterministic_bytes
from openpyxl.styles import Alignment, Font

from csf_verify.core import load_catalog, load_core
from csf_verify.profiles import load_profile

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "examples" / "device-lifecycle" / "uc3" / "analysis-uc3.xlsx"
CLEAN_OUT = ROOT / "examples" / "device-lifecycle" / "clean" / "analysis-uc3-clean.xlsx"
COMMUNITY_OUT = ROOT / "examples" / "device-lifecycle" / "uc3" / "community-profile.xlsx"
COMMUNITY_TEMPLATE = (
    ROOT
    / "reference"
    / "nist-csf-2.0-community-profile"
    / "CSF_2-0_community_profile_template_draft.xlsx"
)
MANDATORY = {"FSR-GV-01", "FSR-AC-01", "FSR-DT-01", "FSR-VM-01", "FSR-IR-01"}
PRIORITY_ORDER = ["Mandatory", "High", "Medium", "Low"]
KEY = re.compile(r"\bFSR-[A-Z]{2,3}-\d{2}\b|\bISP \d+\.\d+|\bR-\d{2}\b")

DEFAULT = {
    "N": "Not addressed — the sources set no target for this outcome. Best practice applied: "
    "Define, approve and document a target for this outcome under NIST CSF 2.0 and NIST SP "
    "800-53 Rev. 5.",
    "O": "The CISO keeps the approved target and its evidence in the security program record.",
    "P": "CISO",
    "Q": "None — best practice applied",
    "L": "Low",
}

# outcome ID -> cells. Subcategory rows not listed get DEFAULT.
ROWS: dict[str, dict[str, str]] = {
    "GV.OC-01": {
        "N": "Addressed — Review program goals against the mission of keeping transit fleets "
        "connected and safe every year.",
        "O": "Minutes of the CEO's annual program review list the goals set from contract "
        "service levels.",
        "P": "Chief Executive Officer, CISO",
        "Q": "ISP 2.1",
        "L": "Medium",
        "H": "Strength — The CEO reviewed program goals in March 2026.",
    },
    "GV.OC-02": {
        "N": "Partially addressed — The security report goes to each transit authority every "
        "quarter, including the smaller agencies.",
        "O": "Delivery receipts show a quarterly security report for every contracted agency.",
        "P": "CISO",
        "Q": "FSR-GV-01; ISP 2.1",
        "L": "Mandatory",
    },
    "GV.OC-03": {
        "N": "Addressed — Maintain the register of legal, regulatory and contractual security "
        "obligations and review it every year with legal counsel.",
        "O": "The obligations register shows a dated annual review signed by legal counsel.",
        "P": "CISO, General Counsel",
        "Q": "ISP 2.3",
        "L": "Medium",
    },
    "GV.OC-04": {"C": "Partly"},
    "DE.CM-06": {
        "C": "no",
        "D": "Larkspur runs its own fleet monitoring; no external provider is involved.",
    },
    "GV.RM-02": {
        "N": "Addressed — Keep every customer-facing service outage under four hours, as the "
        "approved risk appetite states.",
        "O": "Outage reports record duration; none exceeds four hours without a documented "
        "exception.",
        "P": "CISO, Fleet Operations Manager",
        "Q": "ISP 3.2; R-05",
        "L": "High",
    },
    "GV.RR-02": {
        "N": "Partially addressed — Define security duties in role descriptions for all staff "
        "and contractors.",
        "O": "Every role description in the HR system has a security duties section.",
        "P": "CISO, HR Manager",
        "Q": "Information Security Policy",
        "L": "Medium",
    },
    "GV.PO-01": {
        "N": "Addressed — Publish the Information Security Policy on the intranet, have the "
        "Chief Executive Officer approve it, and require every employee and contractor to "
        "acknowledge it at onboarding and every year after that, with acknowledgements recorded "
        "in the HR system and chased by line managers within thirty days, so that no member of "
        "staff works without a current acknowledgement on file.",
        "O": "The HR system shows a current policy acknowledgement for every employee and "
        "contractor.",
        "P": "CISO, HR Manager",
        "Q": "ISP 1.3",
        "L": "Medium",
    },
    "GV.PO-02": {
        "N": "Addressed — Review and update every security policy at least once a year.",
        "O": "Each policy shows a review date within the last twelve months.",
        "P": "CISO",
        "Q": "ISP 1.4",
        "L": "Medium",
    },
    "GV.SC-05": {
        "N": "Addressed — Flow customer security requirements down to every subcontractor "
        "contract, including the roadside sensor vendor.",
        "O": "Every subcontractor contract contains the security flow-down clause.",
        "P": "Procurement Manager",
        "Q": "FSR-GV-02; ISP 9.1",
        "L": "High",
    },
    "ID.AM-01": {
        "N": "Partially addressed — Record every fleet device, including depot spares, in the "
        "inventory within five working days of a change.",
        "O": "Weekly reconciliation reports show inventory and telematics platform counts "
        "agree, depot spares included.",
        "P": "Fleet Operations Manager",
        "Q": "R-06",
        "L": "Medium",
    },
    "ID.AM-02": {
        "N": "Record firmware and software versions for every device model, including roadside "
        "sensors.",
        "O": "The inventory shows a firmware version for every gateway and sensor.",
        "P": "Fleet Operations Manager",
        "Q": "R-02",
        "L": "Medium",
    },
    "ID.AM-08": {
        "N": "Addressed — Replace every end-of-support device within 90 days of its end of "
        "support date.",
        "O": "The inventory shows no device in service more than 90 days past its support end "
        "date.",
        "P": "Fleet Operations Manager, Procurement Manager",
        "Q": "FSR-EOL-01; R-01",
        "L": "High",
    },
    "ID.RA-01": {
        "N": "Addressed — Scan all field devices, roadside sensors included, for vulnerabilities "
        "every month.",
        "O": "Monthly scan reports cover every gateway and sensor in the inventory.",
        "P": "The SOC lead runs the scans every month and reports the results to the CISO.",
        "Q": "FSR-VM-02; R-04",
        "L": "High",
    },
    "ID.RA-05": {
        "N": "Addressed — Rate every risk for likelihood and impact in the risk register.",
        "O": "Every risk register entry carries a likelihood and impact rating.",
        "P": "CISO",
        "Q": "ISP 3.3",
        "L": "Medium",
    },
    "ID.RA-06": {
        "N": "Addressed — Document a treatment with an owner and a due date for every risk "
        "above appetite.",
        "O": "Every register entry above appetite names an owner and a due date.",
        "P": "CISO",
        "Q": "ISP 3.4; R-06",
        "L": "Medium",
    },
    "PR.AA-01": {
        "N": "Addressed — Issue a unique identity to every user, service and device.",
        "O": "Identity records show no shared user accounts and one certificate per gateway.",
        "P": "Security Operations Lead",
        "Q": "ISP 5.1",
        "L": "Medium",
        "M": "3",
    },
    "PR.AA-03": {
        "N": "Addressed — Require multi-factor authentication for all remote and administrative "
        "access.",
        "O": "Access logs show MFA on every remote and administrative sign-in.",
        "P": "Security Operations Lead",
        "Q": "R-03; FSR-AC-01; ISP 5.3",
        "L": "Mandatory",
    },
    "PR.AA-05": {
        "N": "Addressed — Review administrator access every quarter and retire the shared depot "
        "maintenance account.",
        "O": "Quarterly access review records exist; no shared maintenance account remains.",
        "P": "Security Operations Lead",
        "Q": "FSR-AC-02; ISP 5.4",
        "L": "High",
        "S": "FSR-AC-02 (quarterly) is stricter than ISP 5.4 (every six months); the stricter "
        "cadence governs.",
    },
    "PR.AT-02": {
        "N": "Partially addressed — Train all staff every year. Best practice applied: Give "
        "privileged users role-based security training every year (NIST SP 800-50 Rev. 1).",
        "O": "Training records show role-based training for every privileged user.",
        "P": "",
        "Q": "ISP 6.1",
        "L": "Low",
    },
    "PR.DS-01": {
        "N": "Partially addressed — Encrypt data at rest on gateways and servers. Best practice "
        "applied: Require storage encryption in the next roadside sensor purchase (NIST SP "
        "800-111).",
        "O": "Configuration records show encryption on every gateway and server.",
        "P": "Fleet Operations Manager, Procurement Manager",
        "Q": "ISP 7.1",
        "L": "Medium",
    },
    "PR.DS-02": {
        "N": "Addressed — Enforce TLS 1.2 or higher on all device-to-cloud traffic (FSR-DT-01).",
        "O": "Platform configuration rejects connections below TLS 1.2.",
        "P": "Security Operations Lead",
        "Q": "FSR-DT-01",
        "L": "Mandatory",
    },
    "PR.DS-11": {
        "N": "Addressed — Run nightly backups and test restores of device services every quarter.",
        "O": "Backup logs show nightly runs; restore test reports exist for every quarter.",
        "P": "Fleet Operations Manager",
        "Q": "FSR-BK-01, ISP 7.2; R-08",
        "L": "Medium",
    },
    "PR.IR-02": {
        "C": "no",
        "N": "Not addressed — hosting facilities belong to the cloud provider. Best practice "
        "applied: Review the provider's SOC 2 Type II report every year.",
        "O": "The provider's current SOC 2 Type II report is on file with review notes.",
        "P": "CISO",
        "Q": "None — out of scope of the sources",
        "L": "Low",
    },
    "PR.PS-02": {
        "N": "Addressed — Apply critical patches to field devices within 14 days and all other "
        "patches within 30 days.",
        "O": "Patch reports show critical patches installed within 14 days on every device.",
        "P": "Fleet Operations Manager, Security Operations Lead",
        "Q": "FSR-VM-01; R-01; R-02",
        "L": "High",
        "S": "FSR-VM-01 (14 days) is stricter than the patch procedure (30 days); the stricter "
        "figure governs. All fleet devices run vendor-supported firmware today, so no exception "
        "process is needed.",
    },
    "PR.PS-04": {
        "N": "Addressed — Keep platform and gateway security logs centrally for 13 months.",
        "O": "The central log platform holds platform and gateway security events going back "
        "thirteen months, and a quarterly sample of closed investigations confirms that all "
        "the events each investigation needed were still available, searchable and complete "
        "when the investigators asked for them.",
        "P": "Security Operations Lead",
        "Q": "FSR-LG-01; ISP 8.2; R-07",
        "L": "Medium",
        "S": "ISP 8.2 (13 months) is stricter than FSR-LG-01 (12 months); 13 months governs.",
    },
    "DE.CM-01": {
        "N": "Addressed — Monitor networks continuously for anomalous activity.",
        "O": "Monitoring dashboards and alert records cover every network segment.",
        "P": "Security Operations Lead",
        "Q": "ISP 8.1",
        "L": "Medium",
    },
    "DE.CM-02": {
        "N": "Not addressed — the sources set no target. Install camera coverage at every depot.",
        "O": "Camera coverage maps exist for every depot.",
        "P": "Facilities Manager",
        "Q": "None — no source covers depots",
        "L": "Low",
    },
    "DE.CM-09": {
        "N": "Partially addressed — Run anti-malware on all servers. Best practice applied: "
        "Verify gateway firmware integrity at every boot (NIST SP 800-193).",
        "O": "Server agents report healthy; gateway boot logs record integrity checks.",
        "P": "Security Operations Lead",
        "Q": "ISP 8.3",
        "L": "Critical",
    },
    "RS.MA-01": {
        "N": "Addressed — Activate the incident response plan for every P1 or P2 incident and "
        "strive to name an incident commander within 30 minutes.",
        "O": "Incident tickets record activation time and the named incident commander.",
        "P": "Security Operations Lead",
        "Q": "FSR-IR-01",
        "L": "Mandatory",
    },
    "RS.CO-02": {
        "N": "Addressed — Notify each affected transit authority within 24 hours of an incident "
        "affecting its service.",
        "O": "Incident tickets record the customer notification time.",
        "P": "CISO",
        "Q": "FSR-IR-01",
        "L": "Mandatory",
    },
    "RS.MI-02": {
        "N": "Not addressed — the sources set no eradication target. Best practice applied: "
        "Reimage affected gateways from a known-good firmware image.",
        "O": "Incident tickets record the firmware image used to reimage each gateway.",
        "P": "Security Operations Lead",
        "Q": "None — best practice applied",
        "L": "Low",
    },
}

# Rows whose only source is the policy (ISP, the handbook kind) but which target Medium: column S
# says why, since the selection rule's default for them is Low. GV.OC-01 is planted without it.
POLICY_ONLY_JUSTIFIED = {
    "GV.OC-03",
    "GV.RR-02",
    "GV.PO-01",
    "GV.PO-02",
    "ID.RA-05",
    "PR.AA-01",
    "PR.DS-01",
    "DE.CM-01",
    "DE.CM-09",
}
POLICY_ONLY_S = (
    "No requirement or register entry speaks to this outcome; Medium because the Information "
    "Security Policy makes it a standing obligation."
)

DROPPED = {"ID.IM"}  # Category row left out
ROLLUP_TIER = {"DE": "Tier 3", "RS.MA": ""}  # planted; other roll-ups get 3 (Function) or 2
LEFT_OUT_OF_ASSUMPTIONS = {"RC.CO-04"}

# Privacy Framework 1.0 rows after the CSF rows: outcome ID -> outcome text as written (None:
# the Privacy Framework Core text). The planted version changes one word of ID.IM-P2, paraphrases
# CT.DM-P1, writes PR.DS-P1 as PR.DS-P9 (not in the Privacy Framework 1.0 Core) and leaves out
# CT.DP-P2, which the community profile selects.
PRIVACY_N = (
    "Not addressed — the sources set no target for this outcome. Best practice applied: Define, "
    "approve and document a target for this outcome under the NIST Privacy Framework 1.0."
)
PRIVACY_ROWS: dict[str, str | None] = {
    "ID.IM-P1": None,
    "ID.IM-P2": "Owners or operators (e.g., the organization or third parties such as service "
    "providers, partners, customers, and developers) and their roles with respect to the "
    "systems/products/services and components (e.g., internal or external) that process data "
    "are recorded.",
    "CT.DM-P1": "Riders can see what is stored about them.",
    "PR.DS-P9": "PR.DS-P1",  # the text of PR.DS-P1
}
CLEAN_PRIVACY_ROWS: dict[str, str | None] = {
    "ID.IM-P1": None,
    "ID.IM-P2": None,
    "CT.DM-P1": None,
    "PR.DS-P1": None,
    "CT.DP-P2": None,
}

# Each planted mistake and the rule expected to catch it (also in the example's README).
PLANTED = {
    "Category row ID.IM dropped": "row-set",
    "PR.AT-02 column P blank": "no-blank",
    "GV.OC-01 current-state column H filled": "untouched-columns",
    "GV.OC-04 column C 'Partly'": "c-values",
    "PR.IR-02 excluded (C = no) with no rationale in D": "d-when-excluded",
    "DE.CM-09 Target Priority 'Critical'": "l-values",
    "PR.PS-02 cites Mandatory FSR-VM-01 but targets High": "mandatory-floor",
    "PR.AA-01 Target CSF Tier set on a Subcategory row": "m-subcategory-blank",
    "RS.MA Category row has no Target CSF Tier": "m-rollup-filled",
    "DE Function row Target CSF Tier 'Tier 3'": "m-values",
    "ID.AM-02 column N states no epistemic state": "n-state",
    "DE.CM-02 Not addressed target without 'Best practice applied:'": "not-addressed-best-practice",
    "RS.MI-02 best practice with no standard named": "best-practice-names-standard",
    "PR.DS-02 citation inline in column N": "n-no-citations",
    "GV.OC-02 column N starts 'The'": "n-imperative",
    "GV.PO-01 column N over 55 words": "n-word-limit",
    "PR.PS-04 column O over 40 words": "o-word-limit",
    "ID.RA-01 column P is a sentence, not role titles": "p-role-titles",
    "RS.MA-01 'strive to'": "tone-terms",
    "GV.RR-02 column Q names a document, no citation key": "q-citation-required",
    "PR.AA-03 column Q lists the risk entry first": "q-citation-order",
    "Assumptions sheet has no section (e), source fitness": "assumptions-sections",
    "RC.CO-04 Not addressed but missing from the Assumptions sheet": (
        "assumptions-cover-best-practice"
    ),
    "PR.PS-02 claims all devices run supported firmware; 5 LX-200 gateways do not": (
        "records-agree"
    ),
    "DE.CM-06 excluded (C = no), but the community profile selects it": "community-coverage",
    "PR.DS-11 column Q separates FSR-BK-01 and ISP 7.2 with a comma": "q-citation-separator",
    "GV.OC-01 targets Medium on a policy citation alone, with no reason in column S": (
        "l-low-when-unsourced"
    ),
    # Privacy Framework 1.0 rows (rules privacy-framework-1.0.core.*, and community-coverage).
    "PR.DS-P9 is not in the Privacy Framework 1.0 Core": "id-valid",
    "CT.DM-P1 outcome text paraphrased": "text-matches",
    "ID.IM-P2 outcome text has one word changed ('recorded' for 'inventoried')": "text-verbatim",
    "CT.DP-P2 selected by the community profile, but the Target Profile has no row for it": (
        "community-coverage"
    ),
}


# The clean variant: each planted mistake corrected (cells that replace those in ROWS; an empty
# string clears a cell the planted version filled).
CLEAN_ROWS: dict[str, dict[str, str]] = {
    "DE.CM-06": {"C": "yes", "D": ""},
    "GV.OC-01": {"H": "", "S": POLICY_ONLY_S},
    "GV.OC-02": {
        "N": "Partially addressed — Send the security report to each transit authority every "
        "quarter, including the smaller agencies."
    },
    "GV.OC-04": {"C": "yes"},
    "GV.RR-02": {"Q": "ISP 4.1"},
    "GV.PO-01": {
        "N": "Addressed — Have the Chief Executive Officer approve the Information Security "
        "Policy, publish it on the intranet, and record every employee's and contractor's "
        "acknowledgement at onboarding and every year after that."
    },
    "ID.AM-02": {
        "N": "Partially addressed — Record firmware and software versions for every device "
        "model, including roadside sensors."
    },
    "ID.RA-01": {"P": "Security Operations Lead, CISO"},
    "PR.AA-01": {"M": ""},
    "PR.AA-03": {"Q": "FSR-AC-01; ISP 5.3; R-03"},
    "PR.DS-11": {"Q": "FSR-BK-01; ISP 7.2; R-08"},
    "PR.AT-02": {"P": "CISO, HR Manager"},
    "PR.DS-02": {"N": "Addressed — Enforce TLS 1.2 or higher on all device-to-cloud traffic."},
    "PR.IR-02": {"D": "The cloud provider operates the hosting facilities under contract."},
    "PR.PS-02": {
        "L": "Mandatory",
        "S": "FSR-VM-01 (14 days) is stricter than the patch procedure (30 days); the stricter "
        "figure governs. Five LX-200 gateways past end of support are tracked as R-01.",
    },
    "PR.PS-04": {
        "O": "The central log platform holds platform and gateway security events going back "
        "thirteen months."
    },
    "DE.CM-02": {
        "N": "Not addressed — the sources set no target. Best practice applied: Install camera "
        "coverage at every depot (NIST SP 800-53 Rev. 5)."
    },
    "DE.CM-09": {"L": "Medium"},
    "RS.MA-01": {
        "N": "Addressed — Activate the incident response plan for every P1 or P2 incident and "
        "name an incident commander within 30 minutes."
    },
    "RS.MI-02": {
        "N": "Not addressed — the sources set no eradication target. Best practice applied: "
        "Reimage affected gateways from a known-good firmware image (NIST SP 800-61 Rev. 3)."
    },
}


def _kind(key: str) -> int:
    return 0 if key.startswith("FSR-") else 1 if key.startswith("ISP ") else 2


def _rollup_q(keys: list[str]) -> str:
    unique = list(dict.fromkeys(keys))
    ordered = sorted(unique, key=lambda k: (_kind(k), unique.index(k)))
    return "; ".join(ordered) if ordered else "None — no outcome below cites a source"


def subcategory_cells(oid: str, clean: bool = False) -> dict[str, str]:
    cells = {"C": "yes", **DEFAULT}
    cells.update(ROWS.get(oid, {}))
    if clean:
        cells.update(CLEAN_ROWS.get(oid, {}))
    if oid in POLICY_ONLY_JUSTIFIED:
        cells.setdefault("S", POLICY_ONLY_S)
    return cells


def rollup_cells(
    oid: str, level: str, children: list[dict[str, str]], clean: bool = False
) -> dict[str, str]:
    keys = [k for c in children for k in KEY.findall(c["Q"])]
    not_addressed = all(c["N"].startswith("Not addressed") for c in children)
    if not_addressed:
        n = (
            "Not addressed — the sources set no target for these outcomes. Best practice "
            "applied: Meet the best-practice targets of the outcomes below (NIST CSF 2.0)."
        )
    else:
        n = "Partially addressed — Meet the targets set for the outcomes below."
    priorities = [c["L"] for c in children if c["L"] in PRIORITY_ORDER]
    if any(k in MANDATORY for k in keys):
        priority = "Mandatory"
    else:
        priority = min(priorities, key=PRIORITY_ORDER.index) if priorities else "Low"
    tier = "3" if level == "function" else "2"
    return {
        "C": "yes",
        "L": priority,
        "M": tier if clean else ROLLUP_TIER.get(oid, tier),
        "N": n,
        "O": "The rows below carry the evidence for this outcome.",
        "P": "CISO",
        "Q": _rollup_q(keys),
    }


def build(clean: bool = False) -> openpyxl.Workbook:
    core = load_core()
    dropped = set() if clean else DROPPED
    left_out = set() if clean else LEFT_OUT_OF_ASSUMPTIONS
    layout = load_profile("sp1353-ipd.uc3").layout
    assert layout is not None
    letters = list(layout.columns)

    cells_by_id: dict[str, dict[str, str]] = {}
    for e in core.elements:
        if e.level == "subcategory":
            cells_by_id[e.id] = subcategory_cells(e.id, clean)
    for e in core.elements:
        if e.level != "subcategory":
            stem = e.id + ("." if e.level == "function" else "-")
            children = [c for oid, c in cells_by_id.items() if oid.startswith(stem)]
            cells_by_id[e.id] = rollup_cells(e.id, e.level, children, clean)

    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = layout.sheet
    ws.append([layout.columns[c] for c in letters])
    for cell in ws[1]:
        cell.font = Font(bold=True)
    for e in core.elements:
        if e.id in dropped:
            continue
        cells = {"A": e.id, "B": e.text, **cells_by_id[e.id]}
        ws.append([cells.get(c, "") for c in letters])
    privacy = load_catalog("privacy-framework-1.0")
    privacy_rows = CLEAN_PRIVACY_ROWS if clean else PRIVACY_ROWS
    for oid, text in privacy_rows.items():
        element = privacy.get(text or oid)
        written = element.text if element is not None else text
        cells = {"A": oid, "B": written, "C": "yes", **DEFAULT, "N": PRIVACY_N}
        ws.append([cells.get(c, "") for c in letters])
    for col, width in (("A", 12), ("B", 48), ("N", 60), ("O", 50), ("P", 30), ("Q", 30)):
        ws.column_dimensions[col].width = width
    for row in ws.iter_rows(min_row=2):
        for cell in row:
            cell.alignment = Alignment(wrap_text=True, vertical="top")

    asm = wb.create_sheet("Assumptions & Evidence Gaps")
    asm.append(["Section", "Outcome", "Note"])
    asm.append(["(a) No explicit target in the sources", "", ""])
    for e in core.elements:
        n = cells_by_id[e.id]["N"]
        if e.id in dropped or e.id in left_out or "Best practice applied:" not in n:
            continue
        standard = "NIST CSF 2.0" if e.level != "subcategory" else "named in column N"
        asm.append(["(a)", e.id, f"Best practice applied; standard {standard}."])
    for oid in privacy_rows:
        asm.append(["(a)", oid, "Best practice applied; standard named in column N."])
    asm.append(["(b) Cost, tooling, staffing not confirmed", "", ""])
    asm.append(
        [
            "(b)",
            "ID.AM-08",
            "LX-200 replacement is budgeted in the risk register (R-01) but not procured.",
        ]
    )
    asm.append(["(b)", "PR.DS-01", "Encrypting roadside sensors is not funded anywhere."])
    asm.append(["(c) Dependencies and sequencing", "", ""])
    asm.append(
        ["(c)", "ID.AM-02", "Complete the firmware record before setting PR.PS-02 patch targets."]
    )
    asm.append(["(d) Conflicts resolved", "", ""])
    asm.append(["(d)", "PR.AA-05", "Quarterly review (FSR-AC-02) over six months (ISP 5.4)."])
    asm.append(["(d)", "PR.PS-02", "14-day critical patching (FSR-VM-01) over 30 days."])
    asm.append(["(d)", "PR.PS-04", "13-month retention (ISP 8.2) over 12 months (FSR-LG-01)."])
    if clean:
        asm.append(["(e) Source fitness", "", ""])
        asm.append(["(e)", "", "Interview notes are from November 2026 and match the policies."])

    fixed = dt.datetime(2026, 11, 16, 9, 0, 0)
    wb.properties.creator = "csf-verify example generator (synthetic AI output)"
    wb.properties.created = fixed
    wb.properties.modified = fixed
    return wb


# The fictional community profile: outcome ID -> (priority, rationale). "Not included" marks an
# outcome the community considered and left out; outcomes not listed keep a blank priority.
COMMUNITY_NAME = "Connected Transit Fleet Community Profile (fictional)"
COMMUNITY: dict[str, tuple[str, str]] = {
    "GV.OC-03": ("High", "Transit contracts and state rules set security obligations."),
    "GV.SC-05": ("High", "Device makers and carriers must meet contract security terms."),
    "GV.SC-07": ("Moderate", "Supplier risk changes as device models age."),
    "ID.AM-01": ("High", "Every on-board device must be known to be managed."),
    "ID.AM-08": ("High", "Devices stay in service for many years and must be retired safely."),
    "ID.RA-01": ("High", "Unpatched firmware is the community's main exposure."),
    "ID.RA-08": ("Moderate", "Device makers receive vulnerability reports from researchers."),
    "PR.AA-01": ("High", "Shared depot accounts are a known weakness."),
    "PR.AA-03": ("High", "Remote device access must be authenticated."),
    "PR.DS-02": ("High", "Passenger and location data cross public networks."),
    "PR.PS-02": ("High", "Firmware must stay on supported versions."),
    "PR.PS-03": ("Moderate", "Gateways and cameras wear out in vehicles."),
    "PR.IR-01": ("High", "Vehicle networks must be kept apart from passenger Wi-Fi."),
    "PR.IR-02": ("Not included", "Members host in commercial data centers they do not run."),
    "DE.CM-01": ("High", "Cellular links are the main path for attacks."),
    "DE.CM-06": ("High", "Most members rely on outside providers for fleet telematics."),
    "DE.CM-09": ("Moderate", "On-board devices should report tampering."),
    "RS.MA-01": ("High", "Service outages strand riders; response must be fast."),
    "RS.CO-02": ("Moderate", "Transit authorities must hear of incidents promptly."),
    "RC.RP-01": ("High", "Fleets must return to service quickly after an incident."),
}
# Privacy Framework 1.0 outcomes the community also selects, as NIST's Genomic Data profile
# does: outcome ID -> (priority, rationale). Added as rows after the template's CSF rows.
COMMUNITY_PRIVACY: dict[str, tuple[str, str]] = {
    "ID.IM-P1": ("High", "Members must know which systems handle rider and location data."),
    "ID.IM-P2": ("High", "Device makers and carriers process rider data for members."),
    "CT.DM-P1": ("Moderate", "Riders ask transit authorities what data are kept about them."),
    "CT.DP-P2": ("Moderate", "Ridership analytics should not need to identify riders."),
}


def build_community_profile() -> openpyxl.Workbook:
    """NIST's draft Community Profile template, filled in for the fictional community."""
    wb = openpyxl.load_workbook(COMMUNITY_TEMPLATE)
    meta = wb["Profile Metadata"]
    values = {
        "Community Profile Name": COMMUNITY_NAME,
        "Community Profile Version": "1.0",
        "Summary": "CSF 2.0 outcomes that operators of connected transit fleets prioritize.",
        "Target Audience (Community)": "Fictional operators of connected transit fleets.",
        "Community Profile Developer": "csf-verify example generator (synthetic)",
    }
    for row in meta.iter_rows(min_row=2):
        label = str(row[0].value or "").strip()
        if label in values:
            row[2].value = values[label]
    sheet = wb["Community Profile"]
    seen = set()
    for row in sheet.iter_rows(min_row=2):
        oid = str(row[0].value or "").strip()
        if oid in COMMUNITY:
            row[2].value, row[3].value = COMMUNITY[oid]
            seen.add(oid)
    assert seen == set(COMMUNITY), set(COMMUNITY) - seen
    privacy = load_catalog("privacy-framework-1.0")
    for oid, (priority, rationale) in COMMUNITY_PRIVACY.items():
        element = privacy.get(oid)
        assert element is not None, oid
        sheet.append([oid, element.text, priority, rationale])
    fixed = dt.datetime(2026, 11, 16, 9, 0, 0)
    wb.properties.creator = "csf-verify example generator (synthetic community profile)"
    wb.properties.created = fixed
    wb.properties.modified = fixed
    return wb


def main() -> None:
    clean = "--clean" in sys.argv[1:]
    out = CLEAN_OUT if clean else OUT
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_bytes(deterministic_bytes(build(clean)))
    print(f"wrote {out.relative_to(ROOT)}")
    COMMUNITY_OUT.write_bytes(deterministic_bytes(build_community_profile()))
    print(f"wrote {COMMUNITY_OUT.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
