# Larkspur Fleet Services: Cybersecurity Governance Review (GOVERN)

Fictional example for csf-verify: a pretend AI-generated report written to NIST SP 1353 IPD Use Case 1 with every planted mistake corrected.

## 1. Scope and evidence base

This review evaluates cybersecurity risk governance at Larkspur Fleet Services against the six Categories of the CSF 2.0 GOVERN (GV) function. The evidence base is three artifacts and nothing else: the Information Security Policy v3.2, the Device Lifecycle Standard v1.4 and the risk register.

Assessment axis: internal consistency across the three artifacts, that is, whether intent, accountability and risk decisions resolve to the same answer whichever document a reader consults. This is not an assessment of alignment to CSF 2.0 expectations, control adequacy or maturity.

The review is non-prescriptive: it describes what the artifacts show and what follows from it, and does not recommend fixes, which a separate workstream owns.

## 2. Executive summary

Governance intent is stated consistently at the top of the artifacts, but accountability and risk decisions do not resolve to one answer. The key misalignments are the risk appetite, which the policy states only as an outage limit while the register rates nothing against it, and split ownership of device and supplier risk between the CISO, Fleet Operations and Procurement.

## 3. GV evaluation

### Organizational Context (GV.OC)

**Status:** Aligned

Information Security Policy §2.1 ties the security program to the mission of keeping transit fleets connected and safe, and Information Security Policy §2.3 keeps a register of legal, regulatory and contractual obligations. Device Lifecycle Standard §2.2 names the cloud telematics platform as a critical dependency, and Risk register R-05 treats its outage as a risk. The three artifacts describe the same context.

### Risk Management Strategy (GV.RM)

**Status:** Misaligned

Information Security Policy §3.2 states the risk appetite only as an outage limit of four hours, and Information Security Policy §3.3 requires a likelihood and impact rating for every risk. The risk register records neither ratings nor appetite thresholds for any entry (Risk register R-01 to Risk register R-08), so Information Security Policy §3.4, which applies to risks rated above the appetite, cannot be applied to any of them.

### Roles, Responsibilities, and Authorities (GV.RR)

**Status:** Partial

Information Security Policy §4.1 makes the Chief Executive Officer accountable for cybersecurity risk and the CISO responsible for the program. Device Lifecycle Standard §5.1 gives the CISO approval of device baselines, but the standard itself is owned by the Fleet Operations Manager, and Risk register R-01 and Risk register R-06 assign device risks to Fleet Operations with no stated line to the CISO or the Chief Executive Officer.

### Policy (GV.PO)

**Status:** Partial

Information Security Policy §1.3 and Information Security Policy §1.4 set publication, acknowledgement and annual review for all security policies. Device Lifecycle Standard §6.2 hands end-of-support decisions to a Vendor Patch Management Procedure that is not among the three artifacts, so the policy chain for end of life does not resolve within the evidence base.

### Oversight (GV.OV)

**Status:** Partial

Information Security Policy §2.1 has the Chief Executive Officer review program goals against the mission every year, and Information Security Policy §1.4 has the CISO review policies every year. No artifact assigns review of risk treatment progress: Risk register R-01 (treatment not yet funded) and Risk register R-06 (no due date) show open treatments with no recorded escalation.

### Cybersecurity Supply Chain Risk Management (GV.SC)

**Status:** Partial

Information Security Policy §9.1 places supplier security under a program run by Procurement, while Device Lifecycle Standard §2.3 has Fleet Operations and Procurement rank device and firmware suppliers together. Device Lifecycle Standard §6.1 requires 12 months' notice before end of support, yet Risk register R-01 records LX-200 firmware already past vendor support, and Risk register R-02 records open patch delays from a sensor vendor.

## 4. Governance breakdowns

Policy vs. strategy: the policy sets one outage-based appetite (Information Security Policy §3.2), while the register, which carries the working strategy, ranks no risk against it.

Risk appetite: the appetite covers service outages only, so device, supplier and data risks have no stated threshold in any of the three artifacts.

Accountability: the policy names the Chief Executive Officer as accountable, but the standard and the register place device risk with Fleet Operations, with no stated delegation.

Oversight: annual reviews cover goals and policies; no artifact reviews the progress of risk treatments.

Supply chain: supplier security is run by Procurement in the policy and shared with Fleet Operations in the standard, and the register shows a supplier commitment already missed.

## 5. Governance risk implications

Decision authority: no single role can be shown to own device end-of-life decisions, so an examiner reading the policy and one reading the standard reach different owners.

Regulatory exposure: obligations are registered (Information Security Policy §2.3), but contract terms on supplier notice are not reflected in the register.

Oversight: open treatments can age without review, as Risk register R-06 shows.

Risk acceptance: Risk register R-01 is accepted by default, because its treatment is unfunded and no role is recorded as accepting the risk.

## 6. Appendix: status matrix

| Category | Status | Basis |
| --- | --- | --- |
| GV.OC Organizational Context | Aligned | Mission, obligations and dependencies agree across the artifacts. |
| GV.RM Risk Management Strategy | Misaligned | Appetite and rating rules in the policy are not applied in the register. |
| GV.RR Roles, Responsibilities, and Authorities | Partial | Accountability sits with the CEO; device risk sits with Fleet Operations. |
| GV.PO Policy | Partial | End-of-life policy chain leaves the evidence base. |
| GV.OV Oversight | Partial | Goals and policies are reviewed; risk treatments are not. |
| GV.SC Cybersecurity Supply Chain Risk Management | Partial | Supplier ownership differs between policy and standard. |

Legend

| Status | Meaning on the consistency axis |
| --- | --- |
| Aligned | The artifacts resolve consistently. |
| Partial | Present across the artifacts but internally inconsistent. |
| Misaligned | The artifacts assert conflicting structures. |
| Not addressed | Absent from all three artifacts. |
