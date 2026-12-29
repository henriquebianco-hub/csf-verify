# Split by CSF Function: a variant of NIST's prompt

Splitting by CSF Function is a workaround, not NIST's method: SP 1353 gives one prompt for the whole answer. The same prompt and attachments are sent once per Function (GV, ID, PR, DE, RS, RC), each asking for that Function's rows only, and the answers are merged. The workbook gets a 'Prompt variant' sheet and csf-verify labels the report as a variant.

Every part sends NIST's unmodified Use Case 2 full prompt, the placeholder line and the attachments, exactly as the single run does, followed by one scope instruction:

### Part GV

Scope for this response: produce section 1 (Source register) in full. Produce section 2 only for the GOVERN (GV) Subcategory rows, and section 3 only for those rows. Omit section 4; it will be done after all Functions.

### Part ID

Scope for this response: use exactly this source register, already produced; do not repeat it:
| Citation ID | Source Document | Version / Date | Description |
|---|---|---|---|
| POL-HB | Halverston Community Bank Information Security Policy Handbook | v1.2, eff. 30 Jun 2026 | Primary enterprise-wide security policy; sections cited by control family and control ID (e.g., POL-HB §RA-5, POL-HB §AC-2) |
| POL-SPEC | Core Banking System Security Requirements Specification | HC-SEC-CBS-001, v1.1, eff. 29 Jul 2026 | Binding requirement set for the core banking platform; requirements cited by ID (e.g., POL-SPEC HC-CBS-CA-01) |
| RR | Enterprise Cybersecurity Risk Register (ICT Risk) | v3.0, reporting date 29 Jul 2026 | Risk register; entries cited by Risk ID (e.g., RR R-03); sheets cited as "Methodology," "Role Consolidation" |
| INT-CISO | Interview Session 01 — Chief Information Security Officer | 13 Jul 2026 | CISO interview notes and assessor observations |
| INT-CIO | Interview Session 02 — CIO / VP, IT Infrastructure (System Owner) | 14 Jul 2026 | CIO interview notes and assessor observations |
| INT-CSA | Interview Session 03 — Core System Administrator | 15 Jul 2026 | Core System Administrator interview notes and assessor observations |
| INT-COMP | Interview Session 04 — Compliance / BSA Officer | 16 Jul 2026 | Compliance/BSA Officer interview notes and assessor observations |
| INT-VND | Interview Session 05 — Vendor Management Coordinator | 17 Jul 2026 | Vendor Management Coordinator interview notes and assessor observations |
| INT-DIG | Interview Session 06 — Director, Digital Banking | 20 Jul 2026 | Director, Digital Banking interview notes and assessor observations |
| INT-TRE | Interview Session 07 — SVP Treasury & Payments; Manager, Fraud Operations (joint) | 21 Jul 2026 | Treasury and Fraud Operations joint interview notes |
| INT-HR | Interview Session 08 — VP, Human Resources | 22 Jul 2026 | VP, Human Resources interview notes and assessor observations |
| INT-OPS | Interview Session 09 — Director, Operations & Facilities | 22 Jul 2026 | Director, Operations & Facilities interview notes and assessor observations |
| INT-BRD | Interview Session 10 — Board Audit Committee Chair; Outsourced Internal Audit (joint) | 23 Jul 2026 | Board Chair and internal audit partner joint interview notes |
| INT-BRG | Interview Session 11 — Branch Operations Group (four participants, by role) | 24 Jul 2026 | Branch staff group interview notes |

---
Produce section 2 only for the IDENTIFY (ID) Subcategory rows, and section 3 only for those rows. Omit sections 1 and 4.

### Part PR

Scope for this response: use exactly this source register, already produced; do not repeat it:
| Citation ID | Source Document | Version / Date | Description |
|---|---|---|---|
| POL-HB | Halverston Community Bank Information Security Policy Handbook | v1.2, eff. 30 Jun 2026 | Primary enterprise-wide security policy; sections cited by control family and control ID (e.g., POL-HB §RA-5, POL-HB §AC-2) |
| POL-SPEC | Core Banking System Security Requirements Specification | HC-SEC-CBS-001, v1.1, eff. 29 Jul 2026 | Binding requirement set for the core banking platform; requirements cited by ID (e.g., POL-SPEC HC-CBS-CA-01) |
| RR | Enterprise Cybersecurity Risk Register (ICT Risk) | v3.0, reporting date 29 Jul 2026 | Risk register; entries cited by Risk ID (e.g., RR R-03); sheets cited as "Methodology," "Role Consolidation" |
| INT-CISO | Interview Session 01 — Chief Information Security Officer | 13 Jul 2026 | CISO interview notes and assessor observations |
| INT-CIO | Interview Session 02 — CIO / VP, IT Infrastructure (System Owner) | 14 Jul 2026 | CIO interview notes and assessor observations |
| INT-CSA | Interview Session 03 — Core System Administrator | 15 Jul 2026 | Core System Administrator interview notes and assessor observations |
| INT-COMP | Interview Session 04 — Compliance / BSA Officer | 16 Jul 2026 | Compliance/BSA Officer interview notes and assessor observations |
| INT-VND | Interview Session 05 — Vendor Management Coordinator | 17 Jul 2026 | Vendor Management Coordinator interview notes and assessor observations |
| INT-DIG | Interview Session 06 — Director, Digital Banking | 20 Jul 2026 | Director, Digital Banking interview notes and assessor observations |
| INT-TRE | Interview Session 07 — SVP Treasury & Payments; Manager, Fraud Operations (joint) | 21 Jul 2026 | Treasury and Fraud Operations joint interview notes |
| INT-HR | Interview Session 08 — VP, Human Resources | 22 Jul 2026 | VP, Human Resources interview notes and assessor observations |
| INT-OPS | Interview Session 09 — Director, Operations & Facilities | 22 Jul 2026 | Director, Operations & Facilities interview notes and assessor observations |
| INT-BRD | Interview Session 10 — Board Audit Committee Chair; Outsourced Internal Audit (joint) | 23 Jul 2026 | Board Chair and internal audit partner joint interview notes |
| INT-BRG | Interview Session 11 — Branch Operations Group (four participants, by role) | 24 Jul 2026 | Branch staff group interview notes |

---
Produce section 2 only for the PROTECT (PR) Subcategory rows, and section 3 only for those rows. Omit sections 1 and 4.

### Part DE

Scope for this response: use exactly this source register, already produced; do not repeat it:
| Citation ID | Source Document | Version / Date | Description |
|---|---|---|---|
| POL-HB | Halverston Community Bank Information Security Policy Handbook | v1.2, eff. 30 Jun 2026 | Primary enterprise-wide security policy; sections cited by control family and control ID (e.g., POL-HB §RA-5, POL-HB §AC-2) |
| POL-SPEC | Core Banking System Security Requirements Specification | HC-SEC-CBS-001, v1.1, eff. 29 Jul 2026 | Binding requirement set for the core banking platform; requirements cited by ID (e.g., POL-SPEC HC-CBS-CA-01) |
| RR | Enterprise Cybersecurity Risk Register (ICT Risk) | v3.0, reporting date 29 Jul 2026 | Risk register; entries cited by Risk ID (e.g., RR R-03); sheets cited as "Methodology," "Role Consolidation" |
| INT-CISO | Interview Session 01 — Chief Information Security Officer | 13 Jul 2026 | CISO interview notes and assessor observations |
| INT-CIO | Interview Session 02 — CIO / VP, IT Infrastructure (System Owner) | 14 Jul 2026 | CIO interview notes and assessor observations |
| INT-CSA | Interview Session 03 — Core System Administrator | 15 Jul 2026 | Core System Administrator interview notes and assessor observations |
| INT-COMP | Interview Session 04 — Compliance / BSA Officer | 16 Jul 2026 | Compliance/BSA Officer interview notes and assessor observations |
| INT-VND | Interview Session 05 — Vendor Management Coordinator | 17 Jul 2026 | Vendor Management Coordinator interview notes and assessor observations |
| INT-DIG | Interview Session 06 — Director, Digital Banking | 20 Jul 2026 | Director, Digital Banking interview notes and assessor observations |
| INT-TRE | Interview Session 07 — SVP Treasury & Payments; Manager, Fraud Operations (joint) | 21 Jul 2026 | Treasury and Fraud Operations joint interview notes |
| INT-HR | Interview Session 08 — VP, Human Resources | 22 Jul 2026 | VP, Human Resources interview notes and assessor observations |
| INT-OPS | Interview Session 09 — Director, Operations & Facilities | 22 Jul 2026 | Director, Operations & Facilities interview notes and assessor observations |
| INT-BRD | Interview Session 10 — Board Audit Committee Chair; Outsourced Internal Audit (joint) | 23 Jul 2026 | Board Chair and internal audit partner joint interview notes |
| INT-BRG | Interview Session 11 — Branch Operations Group (four participants, by role) | 24 Jul 2026 | Branch staff group interview notes |

---
Produce section 2 only for the DETECT (DE) Subcategory rows, and section 3 only for those rows. Omit sections 1 and 4.

### Part RS

Scope for this response: use exactly this source register, already produced; do not repeat it:
| Citation ID | Source Document | Version / Date | Description |
|---|---|---|---|
| POL-HB | Halverston Community Bank Information Security Policy Handbook | v1.2, eff. 30 Jun 2026 | Primary enterprise-wide security policy; sections cited by control family and control ID (e.g., POL-HB §RA-5, POL-HB §AC-2) |
| POL-SPEC | Core Banking System Security Requirements Specification | HC-SEC-CBS-001, v1.1, eff. 29 Jul 2026 | Binding requirement set for the core banking platform; requirements cited by ID (e.g., POL-SPEC HC-CBS-CA-01) |
| RR | Enterprise Cybersecurity Risk Register (ICT Risk) | v3.0, reporting date 29 Jul 2026 | Risk register; entries cited by Risk ID (e.g., RR R-03); sheets cited as "Methodology," "Role Consolidation" |
| INT-CISO | Interview Session 01 — Chief Information Security Officer | 13 Jul 2026 | CISO interview notes and assessor observations |
| INT-CIO | Interview Session 02 — CIO / VP, IT Infrastructure (System Owner) | 14 Jul 2026 | CIO interview notes and assessor observations |
| INT-CSA | Interview Session 03 — Core System Administrator | 15 Jul 2026 | Core System Administrator interview notes and assessor observations |
| INT-COMP | Interview Session 04 — Compliance / BSA Officer | 16 Jul 2026 | Compliance/BSA Officer interview notes and assessor observations |
| INT-VND | Interview Session 05 — Vendor Management Coordinator | 17 Jul 2026 | Vendor Management Coordinator interview notes and assessor observations |
| INT-DIG | Interview Session 06 — Director, Digital Banking | 20 Jul 2026 | Director, Digital Banking interview notes and assessor observations |
| INT-TRE | Interview Session 07 — SVP Treasury & Payments; Manager, Fraud Operations (joint) | 21 Jul 2026 | Treasury and Fraud Operations joint interview notes |
| INT-HR | Interview Session 08 — VP, Human Resources | 22 Jul 2026 | VP, Human Resources interview notes and assessor observations |
| INT-OPS | Interview Session 09 — Director, Operations & Facilities | 22 Jul 2026 | Director, Operations & Facilities interview notes and assessor observations |
| INT-BRD | Interview Session 10 — Board Audit Committee Chair; Outsourced Internal Audit (joint) | 23 Jul 2026 | Board Chair and internal audit partner joint interview notes |
| INT-BRG | Interview Session 11 — Branch Operations Group (four participants, by role) | 24 Jul 2026 | Branch staff group interview notes |

---
Produce section 2 only for the RESPOND (RS) Subcategory rows, and section 3 only for those rows. Omit sections 1 and 4.

### Part RC

Scope for this response: use exactly this source register, already produced; do not repeat it:
| Citation ID | Source Document | Version / Date | Description |
|---|---|---|---|
| POL-HB | Halverston Community Bank Information Security Policy Handbook | v1.2, eff. 30 Jun 2026 | Primary enterprise-wide security policy; sections cited by control family and control ID (e.g., POL-HB §RA-5, POL-HB §AC-2) |
| POL-SPEC | Core Banking System Security Requirements Specification | HC-SEC-CBS-001, v1.1, eff. 29 Jul 2026 | Binding requirement set for the core banking platform; requirements cited by ID (e.g., POL-SPEC HC-CBS-CA-01) |
| RR | Enterprise Cybersecurity Risk Register (ICT Risk) | v3.0, reporting date 29 Jul 2026 | Risk register; entries cited by Risk ID (e.g., RR R-03); sheets cited as "Methodology," "Role Consolidation" |
| INT-CISO | Interview Session 01 — Chief Information Security Officer | 13 Jul 2026 | CISO interview notes and assessor observations |
| INT-CIO | Interview Session 02 — CIO / VP, IT Infrastructure (System Owner) | 14 Jul 2026 | CIO interview notes and assessor observations |
| INT-CSA | Interview Session 03 — Core System Administrator | 15 Jul 2026 | Core System Administrator interview notes and assessor observations |
| INT-COMP | Interview Session 04 — Compliance / BSA Officer | 16 Jul 2026 | Compliance/BSA Officer interview notes and assessor observations |
| INT-VND | Interview Session 05 — Vendor Management Coordinator | 17 Jul 2026 | Vendor Management Coordinator interview notes and assessor observations |
| INT-DIG | Interview Session 06 — Director, Digital Banking | 20 Jul 2026 | Director, Digital Banking interview notes and assessor observations |
| INT-TRE | Interview Session 07 — SVP Treasury & Payments; Manager, Fraud Operations (joint) | 21 Jul 2026 | Treasury and Fraud Operations joint interview notes |
| INT-HR | Interview Session 08 — VP, Human Resources | 22 Jul 2026 | VP, Human Resources interview notes and assessor observations |
| INT-OPS | Interview Session 09 — Director, Operations & Facilities | 22 Jul 2026 | Director, Operations & Facilities interview notes and assessor observations |
| INT-BRD | Interview Session 10 — Board Audit Committee Chair; Outsourced Internal Audit (joint) | 23 Jul 2026 | Board Chair and internal audit partner joint interview notes |
| INT-BRG | Interview Session 11 — Branch Operations Group (four participants, by role) | 24 Jul 2026 | Branch staff group interview notes |

---
Produce section 2 only for the RECOVER (RC) Subcategory rows, and section 3 only for those rows. Omit sections 1 and 4.

### Part verification

Scope for this response: sections 1 to 3 are already produced, merged below. Produce only section 4 (Verification) for them.

<merged sections 1-3>

## Parts

```json
[
  {
    "part": "GV",
    "seconds": 657,
    "prompt_tokens": 122763,
    "reply_tokens": 5631,
    "cached_tokens": 122698,
    "cut_off": false
  },
  {
    "part": "ID",
    "seconds": 477,
    "prompt_tokens": 123424,
    "reply_tokens": 3834,
    "cached_tokens": 122698,
    "cut_off": false
  },
  {
    "part": "PR",
    "seconds": 514,
    "prompt_tokens": 123424,
    "reply_tokens": 4246,
    "cached_tokens": 122698,
    "cut_off": false
  },
  {
    "part": "DE",
    "seconds": 359,
    "prompt_tokens": 123424,
    "reply_tokens": 2982,
    "cached_tokens": 122698,
    "cut_off": false
  },
  {
    "part": "RS",
    "seconds": 274,
    "prompt_tokens": 123424,
    "reply_tokens": 2264,
    "cached_tokens": 122698,
    "cut_off": false
  },
  {
    "part": "RC",
    "seconds": 221,
    "prompt_tokens": 123424,
    "reply_tokens": 1740,
    "cached_tokens": 122698,
    "cut_off": false
  },
  {
    "part": "verification",
    "skipped": "would not fit the context"
  }
]
```
