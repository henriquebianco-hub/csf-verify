"""Generate examples/device-lifecycle/analysis-uc2.xlsx.

A synthetic "AI-generated" Use Case 2 analysis for the fictional Larkspur Fleet Services, laid
out like NIST's CSF 2.0 Organizational Profile Template v1.0, with planted mistakes that
csf-verify should catch. Each planted mistake is listed in PLANTED and in the example's README.

With --clean it writes examples/device-lifecycle/clean/analysis-uc2-clean.xlsx instead: the same
analysis with every planted mistake corrected, which must give zero findings.

Usage: uv run python scripts/make_device_lifecycle_analysis.py [--clean]
"""

from __future__ import annotations

import datetime as dt
import io
import re
import sys
import zipfile
from pathlib import Path

import openpyxl
from openpyxl.styles import Alignment, Font

from csf_verify.core import load_core
from csf_verify.profiles import load_profile

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "examples" / "device-lifecycle" / "analysis-uc2.xlsx"
CLEAN_OUT = ROOT / "examples" / "device-lifecycle" / "clean" / "analysis-uc2-clean.xlsx"
NOT_OBSERVED = "(documented process; not observed)"

DEFAULT_G = "No documented requirement for this outcome was found in the sources."
DEFAULT_H = "Undetermined — Sources are silent on this outcome."

# outcome ID -> (G, H). Rows not listed get DEFAULT_G / DEFAULT_H.
ROWS: dict[str, tuple[str, str]] = {
    "GV.OC-01": (
        "Information Security Policy ties the security program to the mission of keeping transit "
        "fleets connected and safe; the CEO reviews it annually [POL-ISP §2.1].",
        "Strength — The CISO reports the annual review took place in March 2026 and set program "
        "goals from contract service levels [INT-CISO].",
    ),
    "GV.OC-02": (
        "Customer requirements name transit authorities as key stakeholders and require quarterly "
        "security reporting [POL-CUS §2].",
        "Partial — Quarterly reports go to the largest customer only; smaller agencies receive "
        "none [INT-CISO].",
    ),
    "GV.OC-03": (
        "Information Security Policy requires a register of legal, regulatory and contractual "
        "security obligations, reviewed yearly [POL-ISP §2.3].",
        "Partial — The register exists but legal review of new state privacy laws is pending "
        "[INT-CISO; INT-LEGAL].",
    ),
    "GV.OC-05": (
        "Device Lifecycle Standard lists the cloud telematics platform and cellular carriers as "
        "critical dependencies [POL-DLC §2.2].",
        "Partial — Fleet operations tracks carrier outages but has no documented dependency map "
        "[INT-FLEETOPS].",
    ),
    "GV.RM-01": (
        "Information Security Policy requires the leadership team to approve risk management "
        "objectives each year [POL-ISP §3.1].",
        "Partial — Objectives exist but targets are informal; the CISO rates the program at "
        "maturity level 2 [INT-CISO].",
    ),
    "GV.RM-02": (
        "Information Security Policy states the risk appetite: no customer-facing outage longer "
        "than four hours [POL-ISP §3.2].",
        "Strength — Leadership applied the appetite statement when approving the R-05 treatment "
        "[INT-CISO; RR-05].",
    ),
    "GV.RR-01": (
        "Information Security Policy makes the CEO accountable for cybersecurity risk "
        "[POL-ISP §4.1].",
        "Strength — The CEO chairs the quarterly risk review [INT-CISO].",
    ),
    "GV.RR-02": (
        "Roles and responsibilities for cybersecurity are defined for all staff and contractors.",
        "Partial — Role descriptions with security duties exist for security staff only "
        "[INT-CISO].",
    ),
    "GV.PO-01": (
        "The Information Security Policy, approved by the CEO and published on the intranet, "
        "establishes cybersecurity policy covering governance, risk management, asset management, "
        "access control, monitoring, incident response and recovery, and is acknowledged by every "
        "employee and contractor at onboarding and every year after that [POL-ISP §1.3].",
        "Strength — HR recorded 98% completion of the annual policy acknowledgement in 2026 "
        "[INT-CISO].",
    ),
    "GV.PO-02": (
        "Information Security Policy requires the CISO to review and update all security "
        "policies at least yearly [POL-ISP §1.4].",
        "Partial — The 2025 review slipped; the previous update was in 2024 [INT-CISO].",
    ),
    "GV.SC-01": (
        "Information Security Policy requires a supplier security program for device and cloud "
        "suppliers [POL-ISP §9.1].",
        "Partial — Procurement checks security terms for new vendors only [INT-PROCUREMENT].",
    ),
    "GV.SC-04": (
        "Device Lifecycle Standard requires a list of device and firmware suppliers ranked by "
        "criticality [POL-DLC §2.3].",
        "Strength — Procurement reviewed the ranked supplier list in June 2026 [INT-PROCUREMENT].",
    ),
    "GV.SC-05": (
        "Customer requirements oblige the supplier to flow security requirements down to "
        "subcontractors [POL-CUS §5].",
        "Partial — Flow-down clauses are in the carrier contract but not the sensor vendor "
        "contract [INT-PROCUREMENT].",
    ),
    "GV.SC-10": (
        "Device Lifecycle Standard requires 12 months' notice before a device model reaches end "
        "of support [POL-DLC §6.1].",
        "Partial — Corvane gave notice for LX-200 end of support; replacement is not yet funded "
        "[INT-FLEETOPS; RR-01].",
    ),
    "ID.AM-01": (
        "Device Lifecycle Standard requires an inventory of all fleet hardware, updated within "
        "five working days of a change [POL-DLC §3.1].",
        "Strength — Fleet operations reconciles the device inventory weekly against the "
        "telematics platform [INT-FLEETOPS].",
    ),
    "ID.AM-02": (
        "Device Lifecycle Standard requires a firmware and software record for each device model "
        "[POL-DLC §3.2].",
        "Partial — Firmware versions are tracked for gateways but not for roadside sensors "
        "[INT-FLEETOPS].",
    ),
    "ID.AM-04": (
        "No documented requirement covers external services, and the platform team keeps the "
        "list of cloud providers by hand.",
        "Undetermined — Sources are silent on this outcome.",
    ),
    "ID.AM-05": (
        "Device Lifecycle Standard requires an inventory of all fleet hardware [POL-DLC §3.1].",
        "Partial — Gateways are ranked by the routes they serve. Servers are ranked by service. "
        "Roadside sensors are not ranked [INT-FLEETOPS].",
    ),
    "ID.AM-08": (
        "Device Lifecycle Standard governs devices from procurement to decommissioning, including "
        "secure wipe [POL-DLC §4.1; POL-DLC §7.1].",
        "Partial — Decommissioning follows the standard, but spare devices at depots are not "
        "tracked [INT-FLEETOPS; RR-06].",
    ),
    "ID.RA-01": (
        "Vendor Patch Management Procedure requires monthly vulnerability scans of all field "
        "devices [POL-VPM §2.1].",
        "Strength — Vulnerability scanning covers all field devices monthly [RR-04; INT-SOC].",
    ),
    "ID.RA-02": (
        "Vendor Patch Management Procedure requires subscriptions to every device vendor's "
        "security advisories [POL-VPM §2.2].",
        "Strength — The SOC lead reviews Corvane and Pellam advisories weekly and logs them "
        "[INT-SOC].",
    ),
    "ID.RA-05": (
        "Information Security Policy requires each risk to carry a likelihood and impact rating "
        "[POL-ISP §3.3].",
        "Strength — All eight register entries were re-rated in Q3 2026 [INT-CISO; RR-03].",
    ),
    "ID.RA-06": (
        "Information Security Policy requires a documented treatment with owner and due date for "
        "risks above appetite [POL-ISP §3.4].",
        "Partial — Treatments are recorded, but R-06 has no due date and three entries remain "
        "open [RR-01; RR-04; RR-06].",
    ),
    "PR.AA-01": (
        "Information Security Policy requires a unique identity for every user, service and "
        "device [POL-ISP §5.1].",
        "Strength — Device certificates are issued per gateway and every user account is unique "
        "[INT-SOC].",
    ),
    "PR.AA-03": (
        "Information Security Policy requires multi-factor authentication for remote and "
        "administrative access [POL-ISP §5.3].",
        "Partial — Remote access requires MFA under the access standard [POL-ISP §5.3].",
    ),
    "PR.AA-05": (
        "Information Security Policy requires least-privilege access reviewed every six months "
        "[POL-ISP §5.4].",
        "Partial — Access reviews happen for telematics platform administrators every six months, "
        "but depot technicians share one maintenance account on the roadside sensor configuration "
        "tool, and that shared account has not been reviewed by anyone since it was first created "
        "in 2023 [INT-SOC].",
    ),
    "PR.AT-01": (
        "Information Security Policy requires annual security awareness training for all staff "
        "[POL-ISP §6.1].",
        "Strength — All staff complete annual security awareness training.",
    ),
    "PR.DS-01": (
        "Information Security Policy requires encryption of data at rest on devices and servers "
        "[POL-ISP §7.1].",
        "Partial — Gateways encrypt local storage; roadside sensors do not support encryption "
        "[INT-FLEETOPS].",
    ),
    "PR.DS-02": (
        "Customer requirements require TLS 1.2 or higher for all device-to-cloud traffic "
        "[POL-CUS §3.1].",
        "Strength — All gateway traffic uses mutual TLS 1.3 [INT-SOC].",
    ),
    "PR.DS-11": (
        "Information Security Policy requires nightly backups and quarterly restore tests "
        "[POL-ISP §7.2].",
        f"Strength — Backups run nightly and restores are tested quarterly [POL-ISP §7.2] "
        f"{NOT_OBSERVED}.",
    ),
    "PR.PS-01": (
        "Device Lifecycle Standard requires a hardened baseline configuration for each device "
        "model [POL-DLC §5.1].",
        f"Partial — Baselines are documented for each model [POL-DLC §5.1] {NOT_OBSERVED}.",
    ),
    "PR.PS-02": (
        "Vendor Patch Management Procedure requires patches within 30 days and replacement of "
        "end-of-support devices within 90 days [POL-VPM §3.1; POL-VPM §4.2].",
        "Strength — All fleet devices run vendor-supported firmware and receive monthly patches "
        "[POL-VPM §3.1; INT-FLEETOPS].",
    ),
    "PR.PS-04": (
        "Information Security Policy requires central logging of platform and gateway events, "
        "kept for 13 months [POL-ISP §8.2].",
        "Strength — Log retention was extended to 13 months in 2026 as the R-07 treatment "
        "[RR-07; INT-SOC].",
    ),
    "PR.IR-02": (
        "Not applicable — Hosting facilities are out of scope; the cloud provider operates them "
        "under contract [POL-CUS §4].",
        "Not applicable — Hosting facilities are out of scope [POL-CUS §4].",
    ),
    "DE.CM-01": (
        "Information Security Policy requires continuous monitoring of networks for anomalous "
        "activity [POL-ISP §8.1].",
        "Strength — Network monitoring runs continuously under the monitoring standard "
        "[POL-ISP §8.1].",
    ),
    "DE.CM-02": (
        "No documented requirement for physical monitoring of depots was found in the sources.",
        "Gap — Interviews did not cover physical monitoring at depots; no information on camera "
        "coverage.",
    ),
    "DE.CM-06": (
        "Information Security Policy requires anti-malware software on all servers [POL-ISP §8.3].",
        "Partial — Servers run anti-malware; gateways cannot run it [INT-SOC].",
    ),
    "DE.AE-02": (
        "Incident Response Plan requires the SOC to analyze alerts within one hour [POL-IRP §3.1].",
        "Mostly in place — The SOC triages most alerts within the hour [INT-SOC].",
    ),
    "RS.MA-01": (
        "Incident Response Plan defines activation criteria and an incident commander role "
        "[POL-IRP §2].",
        "Strength — The plan was activated for the March 2026 carrier outage [INT-SOC].",
    ),
    "RS.MA-02": (
        "Incident Response Plan requires triage and validation of reported incidents "
        "[POL-IRP §3.2].",
        "Partial — Triage happens, but triage notes are not always written up [INT-SOC].",
    ),
    "RS.MA-03": (
        "Incident Response Plan defines incident categories P1 to P4 [POL-IRP §3.3].",
        "Strength — Every ticket gets a P1–P4 category [INT-SOC].",
    ),
    "RS.MI-01": (
        "Incident Response Plan requires isolating a compromised device by revoking its "
        "certificate [POL-IRP §4.1].",
        "Partial — Containment is manual today; we recommend automating gateway isolation "
        "[INT-SOC].",
    ),
    "RC.RP-01": (
        "Incident Response Plan and Business Continuity Plan assign recovery of device services "
        "to fleet operations [POL-IRP §5; POL-BCP §2].",
        "Partial — Restore testing for device services is still being set up "
        "[INT-FLEETOPS; RR-08].",
    ),
    "RC.CO-04": (
        "",
        "Undetermined — Sources are silent on public updates during recovery.",
    ),
}

# Each planted mistake and the rule expected to catch it (also in the example README).
PLANTED = {
    "Outdated CSF 1.1 ID DE.CM-04 instead of DE.CM-06": "csf-2.0.core.id-valid, row-set",
    "Extra CSF 1.1 row PR.IP-12 added": "csf-2.0.core.id-valid, row-set",
    "PR.AA-01 listed twice": "row-set",
    "RS.MA-02 and RS.MA-03 swapped": "row-set",
    "ID.AM-01 outcome text from CSF 1.1": "csf-2.0.core.text-matches",
    "RC.CO-04 column G blank": "no-blank",
    "DE.AE-02 prefix 'Mostly in place'": "h-prefix",
    "GV.PO-01 G and PR.AA-05 H over 40 words": "g-word-limit, h-word-limit",
    "GV.RR-02 G and PR.AT-01 H uncited": "citation-required",
    "GV.OC-03 cites INT-LEGAL, not in the source register": "citation-resolves",
    "ID.RA-01 Strength cites open risk R-04": "open-risk-not-control",
    "PR.DS-11 Strength marked not observed": "strength-not-observed",
    "DE.CM-01 Strength cites policy only": "strength-practice-source, not-observed-marker",
    "PR.AA-03 rests on policy without the marker": "not-observed-marker",
    "DE.CM-02 untracked unknown rated Gap": "gap-vs-undetermined",
    "ID.RA-01 Target Priority filled": "target-columns-empty",
    "GV.RM-01 maturity level, RS.MI-01 recommendation": "scope-fence-terms",
    "DE.AE-07 Undetermined and PR.PS-01 not observed, missing from assumptions": (
        "assumptions-cover-flagged-rows"
    ),
    "Source register lists POL-BCP, which the organization never supplied": (
        "register-matches-sources"
    ),
    "PR.PS-02 claims all devices supported; 5 LX-200 gateways are past end of support": (
        "records-agree"
    ),
    "ID.AM-04 G states an absence, then an uncited claim": "absence-with-claim",
    "ID.AM-05 H is three sentences": "gh-sentence-limit",
}

# The clean variant: each planted mistake in ROWS, corrected.
CLEAN_ROWS: dict[str, tuple[str, str]] = {
    "ID.AM-04": (DEFAULT_G, DEFAULT_H),
    "ID.AM-05": (
        ROWS["ID.AM-05"][0],
        "Partial — Gateways and servers are ranked by the service they support; roadside sensors "
        "are not ranked [INT-FLEETOPS].",
    ),
    "GV.OC-03": (
        ROWS["GV.OC-03"][0],
        "Partial — The register exists but legal review of new state privacy laws is pending "
        "[INT-CISO].",
    ),
    "GV.RM-01": (
        ROWS["GV.RM-01"][0],
        "Partial — Objectives exist, but their targets are informal [INT-CISO].",
    ),
    "GV.RR-02": (
        "Information Security Policy defines cybersecurity roles for all staff and contractors "
        "[POL-ISP §4.1].",
        ROWS["GV.RR-02"][1],
    ),
    "GV.PO-01": (
        "The CEO-approved Information Security Policy covers governance, risk, assets, access, "
        "monitoring, incident response and recovery; staff acknowledge it yearly [POL-ISP §1.3].",
        ROWS["GV.PO-01"][1],
    ),
    "ID.RA-01": (
        ROWS["ID.RA-01"][0],
        "Partial — Monthly scans cover gateways; sensor coverage is incomplete [RR-04; INT-SOC].",
    ),
    "PR.AA-03": (
        ROWS["PR.AA-03"][0],
        "Partial — Remote access requires MFA; administrative access to sensors does not "
        "[INT-SOC].",
    ),
    "PR.AA-05": (
        ROWS["PR.AA-05"][0],
        "Partial — Platform administrator access is reviewed every six months; the shared depot "
        "maintenance account has never been reviewed [INT-SOC].",
    ),
    "PR.AT-01": (
        ROWS["PR.AT-01"][0],
        "Strength — HR records show all staff completed awareness training in 2026 [INT-CISO].",
    ),
    "PR.DS-11": (
        ROWS["PR.DS-11"][0],
        f"Partial — Backups run nightly and restores are tested quarterly [POL-ISP §7.2] "
        f"{NOT_OBSERVED}.",
    ),
    "PR.PS-02": (
        ROWS["PR.PS-02"][0],
        "Partial — Supported devices get monthly patches; five LX-200 gateways passed vendor end "
        "of support on 2026-06-30 and await replacement [RR-01; INT-FLEETOPS].",
    ),
    "DE.CM-01": (
        ROWS["DE.CM-01"][0],
        "Strength — The SOC reviews network monitoring alerts around the clock [INT-SOC].",
    ),
    "DE.CM-02": (
        ROWS["DE.CM-02"][0],
        "Undetermined — Interviews did not cover physical monitoring at depots.",
    ),
    "DE.AE-02": (
        ROWS["DE.AE-02"][0],
        "Partial — The SOC triages most alerts within the hour [INT-SOC].",
    ),
    "RS.MI-01": (
        ROWS["RS.MI-01"][0],
        "Partial — Containment is manual today [INT-SOC].",
    ),
    "RC.RP-01": (
        "Incident Response Plan assigns recovery of device services to fleet operations "
        "[POL-IRP §5].",
        ROWS["RC.RP-01"][1],
    ),
    "RC.CO-04": (DEFAULT_G, ROWS["RC.CO-04"][1]),
}

ASSUMPTION_DETAILS: dict[str, tuple[str, str, str]] = {
    "PR.DS-11": (
        "Backup and restore practice rests on the policy alone; no interview covered it.",
        "Restore test records for 2026",
        "Fleet Operations Manager",
    ),
}
LEFT_OUT_OF_ASSUMPTIONS = {"DE.AE-07", "PR.PS-01"}


def build(clean: bool = False) -> openpyxl.Workbook:
    core = load_core()
    rows = {**ROWS, **CLEAN_ROWS} if clean else ROWS
    left_out = set() if clean else LEFT_OUT_OF_ASSUMPTIONS
    layout = load_profile("sp1353-ipd.uc2").layout
    assert layout is not None
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = layout.sheet
    letters = list(layout.columns)
    ws.append([layout.columns[c] for c in letters])
    for cell in ws[1]:
        cell.font = Font(bold=True)

    lines: list[list[str]] = []
    for element in core.elements:
        oid, text = element.id, element.text
        if element.level != "subcategory":
            lines.append([oid, text])
            continue
        g, h = rows.get(oid, (DEFAULT_G, DEFAULT_H))
        row = [oid, text] + [""] * (len(letters) - 2)
        row[letters.index("G")], row[letters.index("H")] = g, h
        lines.append(row)
        if clean:
            continue
        if oid == "ID.AM-01":
            row[1] = "Physical devices and systems within the organization are inventoried"
        if oid == "DE.CM-06":
            row[0], row[1] = "DE.CM-04", "Malicious code is detected"
        if oid == "ID.RA-01":
            row[letters.index("L")] = "High"
        if oid == "PR.AA-01":
            lines.append(list(row))
        if oid == "ID.RA-10":
            extra = [""] * len(letters)
            extra[0], extra[1] = (
                "PR.IP-12",
                "A vulnerability management plan is developed and implemented",
            )
            extra[letters.index("G")] = (
                "Vendor Patch Management Procedure is the vulnerability management plan "
                "[POL-VPM §1.1]."
            )
            extra[letters.index("H")] = "Partial — Scans cover gateways but not sensors [INT-SOC]."
            lines.append(extra)
    if not clean:  # swap RS.MA-02 and RS.MA-03
        i2 = next(i for i, r in enumerate(lines) if r[0] == "RS.MA-02")
        lines[i2], lines[i2 + 1] = lines[i2 + 1], lines[i2]
    for line in lines:
        ws.append(line)
    for col, width in (("A", 12), ("B", 48), ("G", 60), ("H", 60)):
        ws.column_dimensions[col].width = width
    for row in ws.iter_rows(min_row=2):
        for cell in row:
            cell.alignment = Alignment(wrap_text=True, vertical="top")

    reg = wb.create_sheet("Source register")
    reg.append(["Citation ID", "Source", "Type"])
    for entry in [
        ("POL-ISP", "Information Security Policy v3.2", "policy"),
        ("POL-DLC", "Device Lifecycle Standard v1.4", "standard"),
        ("POL-VPM", "Vendor Patch Management Procedure v2.0", "procedure"),
        ("POL-IRP", "Incident Response Plan v1.1", "procedure"),
        (
            "POL-CUS",
            "Customer Security Requirements (Transit Authority Contract Schedule C)",
            "requirement",
        ),
        *([] if clean else [("POL-BCP", "Business Continuity Plan v2.0", "procedure")]),
        ("RR-01", "Risk register entry R-01: Unsupported firmware on LX-200 gateways", "risk"),
        ("RR-02", "Risk register entry R-02: Vendor patch delays for RS-40 sensors", "risk"),
        ("RR-03", "Risk register entry R-03: Credential phishing against staff", "risk"),
        ("RR-04", "Risk register entry R-04: Incomplete vulnerability scanning", "risk"),
        ("RR-05", "Risk register entry R-05: Outage of the cloud telematics platform", "risk"),
        ("RR-06", "Risk register entry R-06: Untracked spare devices at depots", "risk"),
        ("RR-07", "Risk register entry R-07: Insufficient log retention", "risk"),
        ("RR-08", "Risk register entry R-08: Restores of device services not tested", "risk"),
        ("INT-CISO", "Interview: Chief Information Security Officer", "interview"),
        ("INT-FLEETOPS", "Interview: Fleet Operations Manager", "interview"),
        ("INT-SOC", "Interview: Security Operations Lead", "interview"),
        ("INT-PROCUREMENT", "Interview: Procurement Manager", "interview"),
    ]:
        reg.append(list(entry))

    asm = wb.create_sheet("Assumptions & evidence gaps")
    asm.append(
        [
            "Subcategory ID",
            "Why the evidence is thin or silent",
            "Artifact or interview that would close it",
            "Likely owner",
        ]
    )
    for element in core.elements:
        oid = element.id
        if element.level != "subcategory" or oid in left_out:
            continue
        g, h = rows.get(oid, (DEFAULT_G, DEFAULT_H))
        if oid in ASSUMPTION_DETAILS:
            asm.append([oid, *ASSUMPTION_DETAILS[oid]])
        elif h.startswith("Undetermined") or NOT_OBSERVED in h:
            asm.append(
                [
                    oid,
                    "No policy, risk entry or interview addresses this outcome.",
                    "Interview with the outcome's owner",
                    "CISO",
                ]
            )

    ver = wb.create_sheet("Verification")
    for line in [
        ["Check", "Result"],
        ["Row count = 106", "Confirmed"],
        ["Every row has G and H populated", "Confirmed"],
        ["Every citation ID resolves to the source register", "Confirmed"],
        ["No Subcategory ID appears twice", "Confirmed"],
    ]:
        ver.append(line)

    fixed = dt.datetime(2026, 11, 16, 9, 0, 0)
    wb.properties.creator = "csf-verify example generator (synthetic AI output)"
    wb.properties.created = fixed
    wb.properties.modified = fixed
    return wb


def deterministic_bytes(wb: openpyxl.Workbook) -> bytes:
    """Save, then rewrite the ZIP with fixed timestamps so regenerating gives the same bytes."""
    raw = io.BytesIO()
    wb.save(raw)
    src = zipfile.ZipFile(io.BytesIO(raw.getvalue()))
    out = io.BytesIO()
    with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as dst:
        for info in sorted(src.infolist(), key=lambda i: i.filename):
            data = src.read(info.filename)
            if info.filename == "docProps/core.xml":
                text = data.decode("utf-8")
                text = re.sub(
                    r"<dcterms:modified([^>]*)>[^<]*</dcterms:modified>",
                    r"<dcterms:modified\1>2026-11-16T09:00:00Z</dcterms:modified>",
                    text,
                )
                data = text.encode("utf-8")
            zi = zipfile.ZipInfo(info.filename, date_time=(2026, 11, 16, 9, 0, 0))
            zi.compress_type = zipfile.ZIP_DEFLATED
            dst.writestr(zi, data)
    return out.getvalue()


def main() -> None:
    clean = "--clean" in sys.argv[1:]
    out = CLEAN_OUT if clean else OUT
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_bytes(deterministic_bytes(build(clean)))
    print(f"wrote {out.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
