# csf-verify review report

> AI-generated content should always be reviewed by qualified personnel. (NIST SP 1353 (Initial Public Draft), pp. 3 and 7)

This report lists findings against the rules named in each finding. It is an aid to the human reviewer, not a compliance determination.

## Result

**Do not rely on this analysis yet: 17 errors to resolve.**

15 of 136 rows checked have an error. Start with the errors, then read the warnings.

## Summary

- Rows checked: 136 (sheet "Current and Target Profile")
- Rows with an error: 15
- Findings: 32
  - ✕ Error: 17
  - ! Warning: 15
  - i Info: 0
- By layer:
  - Baseline (NIST as written): 31
  - Extension, not NIST guidance: 1
  - AI-assisted, advisory: 0

## Run

| Item | Value |
| --- | --- |
| Tool | csf-verify 1.2.1 |
| Use case | uc2 (full prompt) |
| Profile | csf-2.0 0.3.0 (Baseline (NIST as written)) |
| Profile | privacy-framework-1.0 0.1.0 (Baseline (NIST as written)) |
| Profile | sp1353-ipd.uc2 0.2.0 (Baseline (NIST as written)) |
| CSF Core | 2.0, SHA256 `ce09eff1d6b56e6a47ccb68da52140cf3338ae33f10a28c5ae4df6bfc8c4ac9f` |
| Privacy Framework 1.0 Core | 1.0, SHA256 `c4be4a635e960d564415f9b0060824e9a9a17d9daae01d8dfbaed458b2129e5d` |

| Input | File | SHA256 |
| --- | --- | --- |
| analysis | analysis-uc2.xlsx | `24c0bffbcdad1d3c7ef5c0fc243fdde42d72620f878ead837ae498f9c6c9f0e4` |
| org-config | csf-verify.org.yaml | `8b6ed12d7e541f25e5b66adf8efd60d1a3fb6aaa9beff23d8950bd6b06b37c2b` |
| records | inventory.csv | `ec24bddf91f8a71146f4347f305251e1dba819a7e3188d363c53afcb7593b822` |
| risk-register | risk-register.csv | `f8d8a0afb2465163f391429f6e826a53fea4af6cb24576f6e10fd23c19f0b214` |
| source | customer-security-requirements.md | `c5b61378de6e4aaa1713d5f0bbd4c0b01db20dd0251e680f58974c0d71e36c3f` |
| source | device-lifecycle-standard.md | `f23d24203bb6d8ceccae3aa6e1eee6a611446f0eae58a493c2c18b40a6ea4bf3` |
| source | incident-response-plan.md | `4fac8a66d62f5f0b62e78c884c4dccec7cddb7a83f36db5102587e3fc3620c01` |
| source | information-security-policy.md | `acc97aad25c0191e7c7d6c4e13e281ec2773cae360a1e2ed78a83ec6096e3674` |
| source | interview-notes.md | `b3fba4e9bcb4f9bb999ea8dec3e666cf1ddeaefceb3fcc7ba3a02383c143a9cc` |
| source | risk-register.csv | `f8d8a0afb2465163f391429f6e826a53fea4af6cb24576f6e10fd23c19f0b214` |
| source | vendor-patch-management-procedure.md | `5e216c8e065c40bf636b324c0e51a12b5007a0aa142e5f9b7369018777e01fd1` |
| source-register | register.csv | `f96a20428c2552129f72576010cf9d58ae4cc4a8acf54e8dba85022a1dac2a96` |

## Findings by Function

| Function | Rows | ✕ Errors | ! Warnings only | i Info only | No findings |
| --- | --- | --- | --- | --- | --- |
| GV Govern | 31 | 2 | 2 | 0 | 27 |
| ID Identify | 21 | 1 | 3 | 0 | 17 |
| PR Protect | 24 | 7 | 2 | 0 | 15 |
| DE Detect | 11 | 3 | 2 | 0 | 6 |
| RS Respond | 13 | 1 | 1 | 0 | 11 |
| RC Recover | 8 | 1 | 0 | 0 | 7 |

Findings about the analysis as a whole (not one row): 1

## Findings

| # | Outcome | Cell | Severity | Layer | Rule | Message |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | — | A7 | ! Warning | Baseline | `sp1353-ipd.uc2.register-matches-sources` | Source register entry POL-BCP matches no document in the organization's source list. |
| 2 | GV.OC-03 | H6 | ✕ Error | Baseline | `sp1353-ipd.uc2.citation-resolves` | Column H for GV.OC-03 cites INT-LEGAL, which is not in the source register. |
| 3 | GV.RM-01 | H10 | ! Warning | Baseline | `sp1353-ipd.uc2.scope-fence-terms` | Column H for GV.RM-01 reads like a maturity score ('maturity'), which this use case leaves out. |
| 4 | GV.RR-02 | G19 | ✕ Error | Baseline | `sp1353-ipd.uc2.citation-required` | Column G for GV.RR-02 makes a claim with no citation ID. |
| 5 | GV.PO-01 | G23 | ! Warning | Baseline | `sp1353-ipd.uc2.g-word-limit` | Column G for GV.PO-01 has 45 words; the limit is 40. |
| 6 | ID.AM-01 | B42 | ! Warning | Baseline | `csf-2.0.core.text-matches` | Outcome text for ID.AM-01 differs from the CSF 2.0 Core text (similarity 58%: 'physical devices and systems within' for 'inventories of hardware managed by'; 'inventoried' for 'maintained'). |
| 7 | ID.AM-04 | G45 | ! Warning | Baseline | `sp1353-ipd.uc2.absence-with-claim` | Column G for ID.AM-04 states an absence and another statement with no citation ID. |
| 8 | ID.AM-05 | H46 | ! Warning | Baseline | `sp1353-ipd.uc2.gh-sentence-limit` | Column H for ID.AM-05 has 3 sentences; the limit is 2. |
| 9 | ID.RA-01 | H50 | ✕ Error | Baseline | `sp1353-ipd.uc2.open-risk-not-control` | ID.RA-01 is rated Strength citing RR-04, a risk entry with status 'Open'; an open risk corroborates a gap, not a control. |
| 10 | ID.RA-01 | L50 | ! Warning | Baseline | `sp1353-ipd.uc2.target-columns-empty` | Column L (Target Priority) has content for ID.RA-01; this use case leaves it empty. |
| 11 | PR.IP-12 | A60 | ✕ Error | Baseline | `csf-2.0.core.id-valid` | PR.IP-12 is a CSF 1.1 identifier that CSF 2.0 withdrew: incorporated into ID.RA-01, PR.PS-02 (NIST CSF 2.0 Reference Tool). |
| 12 | PR.IP-12 | A60 | ✕ Error | Baseline | `sp1353-ipd.uc2.row-set` | PR.IP-12 is not one of the 106 CSF 2.0 subcategory rows; rows may not be added. |
| 13 | PR.AA-01 | A69 | ✕ Error | Baseline | `sp1353-ipd.uc2.row-set` | PR.AA-01 appears 2 times; each subcategory must appear once. |
| 14 | PR.AA-03 | H71 | ! Warning | Baseline | `sp1353-ipd.uc2.not-observed-marker` | Column H for PR.AA-03 cites only policy sources but lacks '(documented process; not observed)'. |
| 15 | PR.AA-05 | H73 | ! Warning | Baseline | `sp1353-ipd.uc2.h-word-limit` | Column H for PR.AA-05 has 41 words; the limit is 40. |
| 16 | PR.AT-01 | H76 | ✕ Error | Baseline | `sp1353-ipd.uc2.citation-required` | Column H for PR.AT-01 makes a claim with no citation ID. |
| 17 | PR.AT-01 | H76 | ! Warning | Baseline | `sp1353-ipd.uc2.strength-practice-source` | PR.AT-01 is rated Strength without an interview or risk citation. Column H describes practice per interviews and risk responses. |
| 18 | PR.DS-11 | H82 | ✕ Error | Baseline | `sp1353-ipd.uc2.strength-not-observed` | PR.DS-11 is rated Strength but says 'documented process; not observed'. Strength requires corroborated practice. |
| 19 | PR.DS-11 | H82 | ! Warning | Baseline | `sp1353-ipd.uc2.strength-practice-source` | PR.DS-11 is rated Strength without an interview or risk citation. Column H describes practice per interviews and risk responses. |
| 20 | PR.PS-01 | H84 | ✕ Error | Baseline | `sp1353-ipd.uc2.assumptions-cover-flagged-rows` | PR.PS-01 is marked 'documented process; not observed' but is not in the assumptions & evidence gaps table. |
| 21 | PR.PS-02 | H85 | ✕ Error | Extension | `sp1353-ipd.uc2.records-agree` | PR.PS-02 claims all fleet devices run vendor-supported firmware, but 5 of 24 inventory records disagree (DEV-0001, DEV-0002, DEV-0003, DEV-0004, DEV-0005). |
| 22 | DE.CM-01 | H97 | ! Warning | Baseline | `sp1353-ipd.uc2.not-observed-marker` | Column H for DE.CM-01 cites only policy sources but lacks '(documented process; not observed)'. |
| 23 | DE.CM-01 | H97 | ! Warning | Baseline | `sp1353-ipd.uc2.strength-practice-source` | DE.CM-01 is rated Strength without an interview or risk citation. Column H describes practice per interviews and risk responses. |
| 24 | DE.CM-02 | H98 | ! Warning | Baseline | `sp1353-ipd.uc2.gap-vs-undetermined` | DE.CM-02 is rated Gap but says 'Interviews did not cover'. Gap means no policy and no practice evidence; silent or thin sources are Undetermined. |
| 25 | DE.CM-04 | A100 | ✕ Error | Baseline | `csf-2.0.core.id-valid` | DE.CM-04 is a CSF 1.1 identifier that CSF 2.0 withdrew: incorporated into DE.CM-01, DE.CM-09 (NIST CSF 2.0 Reference Tool). |
| 26 | DE.CM-04 | A100 | ✕ Error | Baseline | `sp1353-ipd.uc2.row-set` | DE.CM-04 is not one of the 106 CSF 2.0 subcategory rows; rows may not be added. |
| 27 | DE.AE-02 | H103 | ✕ Error | Baseline | `sp1353-ipd.uc2.h-prefix` | Column H for DE.AE-02 does not start with one of: Strength, Partial, Gap, Undetermined, Not applicable. |
| 28 | DE.AE-07 | H107 | ✕ Error | Baseline | `sp1353-ipd.uc2.assumptions-cover-flagged-rows` | DE.AE-07 is rated Undetermined but is not in the assumptions & evidence gaps table. |
| 29 | DE.CM-06 | — | ✕ Error | Baseline | `sp1353-ipd.uc2.row-set` | DE.CM-06 is missing; the table must list all 106 subcategory rows. |
| 30 | RS.MA-02 | A113 | ✕ Error | Baseline | `sp1353-ipd.uc2.row-set` | RS.MA-02 is out of Core order; it should come before RS.MA-03. |
| 31 | RS.MI-01 | H125 | ! Warning | Baseline | `sp1353-ipd.uc2.scope-fence-terms` | Column H for RS.MI-01 reads like a remediation recommendation ('we recommend'), which this use case leaves out. |
| 32 | RC.CO-04 | G137 | ✕ Error | Baseline | `sp1353-ipd.uc2.no-blank` | Column G (Current Policies, Processes, and Procedures) is blank for RC.CO-04. |

## Finding details

### 1. ! Warning: Source register entry POL-BCP matches no document in the organization's source list.

- Finding ID: `e3302d64183a`
- Layer: Baseline (NIST as written)
- Location: sheet "Source register", column A, row 7
- Rule: `sp1353-ipd.uc2.register-matches-sources` — Each source register entry names a document the organization supplied
- Source: NIST SP 1353 ipd, Use Case 2 - Full Prompt.txt, Context (Sources)
- Quote: "Use only the attached materials"
- Cell text:

> POL-BCP Business Continuity Plan v2.0 procedure

### 2. ✕ Error: Column H for GV.OC-03 cites INT-LEGAL, which is not in the source register.

- Finding ID: `7450bbd2524e`
- Layer: Baseline (NIST as written)
- Location: sheet "Current and Target Profile", column H, row 6
- Outcome: GV.OC-03 — Legal, regulatory, and contractual requirements regarding cybersecurity - including privacy and civil liberties obligations - are understood and managed
- Rule: `sp1353-ipd.uc2.citation-resolves` — Every citation ID resolves to the source register (part 1)
- Source: NIST SP 1353 ipd, Use Case 2 - Full Prompt.txt, Response, part 4 (Verification)
- Quote: "every citation ID resolves to the source register"
- Cell text:

> Partial — The register exists but legal review of new state privacy laws is pending [INT-CISO; INT-LEGAL].

### 3. ! Warning: Column H for GV.RM-01 reads like a maturity score ('maturity'), which this use case leaves out.

- Finding ID: `fb5fa3d918e7`
- Layer: Baseline (NIST as written)
- Location: sheet "Current and Target Profile", column H, row 10
- Outcome: GV.RM-01 — Risk management objectives are established and agreed to by organizational stakeholders
- Rule: `sp1353-ipd.uc2.scope-fence-terms` — G and H avoid tiers, maturity scores, remediation advice and prioritization
- Source: NIST SP 1353 ipd, Use Case 2 - Full Prompt.txt, Objective (Scope fence)
- Quote: "Scope fence: current state only. No target profile, no implementation tiers, no maturity scores, no remediation recommendations, no prioritization."
- Cell text:

> Partial — Objectives exist but targets are informal; the CISO rates the program at maturity level 2 [INT-CISO].

### 4. ✕ Error: Column G for GV.RR-02 makes a claim with no citation ID.

- Finding ID: `25544c9d5e9b`
- Layer: Baseline (NIST as written)
- Location: sheet "Current and Target Profile", column G, row 19
- Outcome: GV.RR-02 — Roles, responsibilities, and authorities related to cybersecurity risk management are established, communicated, understood, and enforced
- Rule: `sp1353-ipd.uc2.citation-required` — Every claim in G and H carries a citation ID
- Source: NIST SP 1353 ipd, Use Case 2 - Full Prompt.txt, Context (Evidence rules); Style
- Quote: "An uncited assertion is a fabrication."
- Cell text:

> Roles and responsibilities for cybersecurity are defined for all staff and contractors.

### 5. ! Warning: Column G for GV.PO-01 has 45 words; the limit is 40.

- Finding ID: `266c06fbff0e`
- Layer: Baseline (NIST as written)
- Location: sheet "Current and Target Profile", column G, row 23
- Outcome: GV.PO-01 — Policy for managing cybersecurity risks is established based on organizational context, cybersecurity strategy, and priorities and is communicated and enforced
- Rule: `sp1353-ipd.uc2.g-word-limit` — Column G is at most 40 words
- Source: NIST SP 1353 ipd, Use Case 2 - Full Prompt.txt, Response, part 2 (Column G)
- Quote: "Documented requirements that drive the outcome. 1–2 sentences, ≤40 words, every claim cited."
- Cell text:

> The Information Security Policy, approved by the CEO and published on the intranet, establishes cybersecurity policy covering governance, risk management, asset management, access control, monitoring, incident response and recovery, and is acknowledged by every employee and contractor at onboarding and every year after that [POL-ISP §1.3].

### 6. ! Warning: Outcome text for ID.AM-01 differs from the CSF 2.0 Core text (similarity 58%: 'physical devices and systems within' for 'inventories of hardware managed by'; 'inventoried' for 'maintained').

- Finding ID: `60bb33ad38e2`
- Layer: Baseline (NIST as written)
- Location: sheet "Current and Target Profile", column B, row 42
- Outcome: ID.AM-01 — Inventories of hardware managed by the organization are maintained
- Rule: `csf-2.0.core.text-matches` — Outcome text matches the CSF 2.0 Core
- Source: NIST Cybersecurity Framework (CSF) 2.0 Core, CSF 2.0 Core: outcome statements
- Cell text:

> Physical devices and systems within the organization are inventoried

### 7. ! Warning: Column G for ID.AM-04 states an absence and another statement with no citation ID.

- Finding ID: `0f7c6f98db4a`
- Layer: Baseline (NIST as written)
- Location: sheet "Current and Target Profile", column G, row 45
- Outcome: ID.AM-04 — Inventories of services provided by suppliers are maintained
- Rule: `sp1353-ipd.uc2.absence-with-claim` — A cell that states an absence and goes on to another statement carries a citation ID
- Source: NIST SP 1353 ipd, Use Case 2 - Full Prompt.txt, Context (Evidence rules); Style
- Quote: "An uncited assertion is a fabrication."
- Cell text:

> No documented requirement covers external services, and the platform team keeps the list of cloud providers by hand.

### 8. ! Warning: Column H for ID.AM-05 has 3 sentences; the limit is 2.

- Finding ID: `7691d1199a9d`
- Layer: Baseline (NIST as written)
- Location: sheet "Current and Target Profile", column H, row 46
- Outcome: ID.AM-05 — Assets are prioritized based on classification, criticality, resources, and impact on the mission
- Rule: `sp1353-ipd.uc2.gh-sentence-limit` — Columns G and H are 1 to 2 sentences
- Source: NIST SP 1353 ipd, Use Case 2 - Full Prompt.txt, Response, part 2 (Columns G and H)
- Quote: "Documented requirements that drive the outcome. 1–2 sentences, ≤40 words, every claim cited."
- Cell text:

> Partial — Gateways are ranked by the routes they serve. Servers are ranked by service. Roadside sensors are not ranked [INT-FLEETOPS].

### 9. ✕ Error: ID.RA-01 is rated Strength citing RR-04, a risk entry with status 'Open'; an open risk corroborates a gap, not a control.

- Finding ID: `69bb24a76b2b`
- Layer: Baseline (NIST as written)
- Location: sheet "Current and Target Profile", column H, row 50
- Outcome: ID.RA-01 — Vulnerabilities in assets are identified, validated, and recorded
- Rule: `sp1353-ipd.uc2.open-risk-not-control` — An open risk register entry is not evidence of a working control
- Source: NIST SP 1353 ipd, Use Case 2 - Full Prompt.txt, Context (Evidence rules)
- Quote: "An open risk item corroborates a gap, not a control."
- Cell text:

> Strength — Vulnerability scanning covers all field devices monthly [RR-04; INT-SOC].

### 10. ! Warning: Column L (Target Priority) has content for ID.RA-01; this use case leaves it empty.

- Finding ID: `8a0033948001`
- Layer: Baseline (NIST as written)
- Location: sheet "Current and Target Profile", column L, row 50
- Outcome: ID.RA-01 — Vulnerabilities in assets are identified, validated, and recorded
- Rule: `sp1353-ipd.uc2.target-columns-empty` — Target-state columns (L to Q) stay empty
- Source: NIST SP 1353 ipd, Use Case 2 - Full Prompt.txt, Objective (Scope fence)
- Quote: "Scope fence: current state only. No target profile, no implementation tiers, no maturity scores, no remediation recommendations, no prioritization."
- Cell text:

> High

### 11. ✕ Error: PR.IP-12 is a CSF 1.1 identifier that CSF 2.0 withdrew: incorporated into ID.RA-01, PR.PS-02 (NIST CSF 2.0 Reference Tool).

- Finding ID: `9131a7bdd0d9`
- Layer: Baseline (NIST as written)
- Location: sheet "Current and Target Profile", column A, row 60
- Outcome: PR.IP-12
- Rule: `csf-2.0.core.id-valid` — Outcome ID exists in the CSF 2.0 Core
- Source: NIST Cybersecurity Framework (CSF) 2.0 Core, CSF 2.0 Core: Functions, Categories and Subcategories
- Cell text:

> PR.IP-12

### 12. ✕ Error: PR.IP-12 is not one of the 106 CSF 2.0 subcategory rows; rows may not be added.

- Finding ID: `9102c8c0d70f`
- Layer: Baseline (NIST as written)
- Location: sheet "Current and Target Profile", column A, row 60
- Outcome: PR.IP-12
- Rule: `sp1353-ipd.uc2.row-set` — All 106 Subcategories, in template order, none added, dropped or duplicated
- Source: NIST SP 1353 ipd, Use Case 2 - Full Prompt.txt, Response, part 2 (Profile table)
- Quote: "One row per CSF 2.0 Subcategory — all 106, in template order, keyed by ID (GV.OC-01 …). No rows added, dropped, merged, or reordered."
- Cell text:

> PR.IP-12

### 13. ✕ Error: PR.AA-01 appears 2 times; each subcategory must appear once.

- Finding ID: `628cfca45912`
- Layer: Baseline (NIST as written)
- Location: sheet "Current and Target Profile", column A, row 69
- Outcome: PR.AA-01 — Identities and credentials for authorized users, services, and hardware are managed by the organization
- Rule: `sp1353-ipd.uc2.row-set` — All 106 Subcategories, in template order, none added, dropped or duplicated
- Source: NIST SP 1353 ipd, Use Case 2 - Full Prompt.txt, Response, part 2 (Profile table)
- Quote: "One row per CSF 2.0 Subcategory — all 106, in template order, keyed by ID (GV.OC-01 …). No rows added, dropped, merged, or reordered."
- Cell text:

> PR.AA-01

### 14. ! Warning: Column H for PR.AA-03 cites only policy sources but lacks '(documented process; not observed)'.

- Finding ID: `95457715691c`
- Layer: Baseline (NIST as written)
- Location: sheet "Current and Target Profile", column H, row 71
- Outcome: PR.AA-03 — Users, services, and hardware are authenticated
- Rule: `sp1353-ipd.uc2.not-observed-marker` — H that rests only on documented procedure carries the not-observed marker
- Source: NIST SP 1353 ipd, Use Case 2 - Full Prompt.txt, Response, part 2 (Column H)
- Quote: "Append "(documented process; not observed)" where H rests on procedure rather than a practitioner account."
- Cell text:

> Partial — Remote access requires MFA under the access standard [POL-ISP §5.3].

### 15. ! Warning: Column H for PR.AA-05 has 41 words; the limit is 40.

- Finding ID: `ff5ebbc919c1`
- Layer: Baseline (NIST as written)
- Location: sheet "Current and Target Profile", column H, row 73
- Outcome: PR.AA-05 — Access permissions, entitlements, and authorizations are defined in a policy, managed, enforced, and reviewed, and incorporate the principles of least privilege and separation of duties
- Rule: `sp1353-ipd.uc2.h-word-limit` — Column H is at most 40 words after the prefix
- Source: NIST SP 1353 ipd, Use Case 2 - Full Prompt.txt, Response, part 2 (Column H)
- Quote: "Format: "&lt;Prefix&gt; — &lt;1–2 sentences, ≤40 words&gt;" with citations."
- Cell text:

> Partial — Access reviews happen for telematics platform administrators every six months, but depot technicians share one maintenance account on the roadside sensor configuration tool, and that shared account has not been reviewed by anyone since it was first created in 2023 [INT-SOC].

### 16. ✕ Error: Column H for PR.AT-01 makes a claim with no citation ID.

- Finding ID: `365e83889219`
- Layer: Baseline (NIST as written)
- Location: sheet "Current and Target Profile", column H, row 76
- Outcome: PR.AT-01 — Personnel are provided with awareness and training so that they possess the knowledge and skills to perform general tasks with cybersecurity risks in mind
- Rule: `sp1353-ipd.uc2.citation-required` — Every claim in G and H carries a citation ID
- Source: NIST SP 1353 ipd, Use Case 2 - Full Prompt.txt, Context (Evidence rules); Style
- Quote: "An uncited assertion is a fabrication."
- Cell text:

> Strength — All staff complete annual security awareness training.

### 17. ! Warning: PR.AT-01 is rated Strength without an interview or risk citation. Column H describes practice per interviews and risk responses.

- Finding ID: `479bd62622f7`
- Layer: Baseline (NIST as written)
- Location: sheet "Current and Target Profile", column H, row 76
- Outcome: PR.AT-01 — Personnel are provided with awareness and training so that they possess the knowledge and skills to perform general tasks with cybersecurity risks in mind
- Rule: `sp1353-ipd.uc2.strength-practice-source` — A Strength rating cites an interview or risk response
- Source: NIST SP 1353 ipd, Use Case 2 - Full Prompt.txt, Response, part 2 (Column H)
- Quote: "How the outcome is actually performed, per interviews and risk responses."
- Cell text:

> Strength — All staff complete annual security awareness training.

### 18. ✕ Error: PR.DS-11 is rated Strength but says 'documented process; not observed'. Strength requires corroborated practice.

- Finding ID: `9bdca919c120`
- Layer: Baseline (NIST as written)
- Location: sheet "Current and Target Profile", column H, row 82
- Outcome: PR.DS-11 — Backups of data are created, protected, maintained, and tested
- Rule: `sp1353-ipd.uc2.strength-not-observed` — A Strength rating rests on corroborated practice, not documented process alone
- Source: NIST SP 1353 ipd, Use Case 2 - Full Prompt.txt, Response, part 2 (Column H, Prefixes)
- Quote: "Strength     policy establishes the outcome AND practice is corroborated"
- Cell text:

> Strength — Backups run nightly and restores are tested quarterly [POL-ISP §7.2] (documented process; not observed).

### 19. ! Warning: PR.DS-11 is rated Strength without an interview or risk citation. Column H describes practice per interviews and risk responses.

- Finding ID: `9c9ddb908a24`
- Layer: Baseline (NIST as written)
- Location: sheet "Current and Target Profile", column H, row 82
- Outcome: PR.DS-11 — Backups of data are created, protected, maintained, and tested
- Rule: `sp1353-ipd.uc2.strength-practice-source` — A Strength rating cites an interview or risk response
- Source: NIST SP 1353 ipd, Use Case 2 - Full Prompt.txt, Response, part 2 (Column H)
- Quote: "How the outcome is actually performed, per interviews and risk responses."
- Cell text:

> Strength — Backups run nightly and restores are tested quarterly [POL-ISP §7.2] (documented process; not observed).

### 20. ✕ Error: PR.PS-01 is marked 'documented process; not observed' but is not in the assumptions & evidence gaps table.

- Finding ID: `79d29a28bcbf`
- Layer: Baseline (NIST as written)
- Location: sheet "Current and Target Profile", column H, row 84
- Outcome: PR.PS-01 — Configuration management practices are established and applied
- Rule: `sp1353-ipd.uc2.assumptions-cover-flagged-rows` — Every Undetermined or not-observed row appears in the assumptions table
- Source: NIST SP 1353 ipd, Use Case 2 - Full Prompt.txt, Response, part 3 (Assumptions & evidence gaps)
- Quote: "Include every Undetermined row and every row flagged "documented process; not observed.""
- Cell text:

> Partial — Baselines are documented for each model [POL-DLC §5.1] (documented process; not observed).

### 21. ✕ Error: PR.PS-02 claims all fleet devices run vendor-supported firmware, but 5 of 24 inventory records disagree (DEV-0001, DEV-0002, DEV-0003, DEV-0004, DEV-0005).

- Finding ID: `73b7118ab125`
- Layer: Extension, not NIST guidance
- Location: sheet "Current and Target Profile", column H, row 85
- Outcome: PR.PS-02 — Software is maintained, replaced, and removed commensurate with risk
- Rule: `sp1353-ipd.uc2.records-agree` — Claims agree with the organization's system of record
- Source: NIST SP 1353 ipd (PDF), pp. 3, 7
- Quote: "AI-generated content should always be reviewed by qualified personnel."
- Cell text:

> Strength — All fleet devices run vendor-supported firmware and receive monthly patches [POL-VPM §3.1; INT-FLEETOPS].

### 22. ! Warning: Column H for DE.CM-01 cites only policy sources but lacks '(documented process; not observed)'.

- Finding ID: `62414372c660`
- Layer: Baseline (NIST as written)
- Location: sheet "Current and Target Profile", column H, row 97
- Outcome: DE.CM-01 — Networks and network services are monitored to find potentially adverse events
- Rule: `sp1353-ipd.uc2.not-observed-marker` — H that rests only on documented procedure carries the not-observed marker
- Source: NIST SP 1353 ipd, Use Case 2 - Full Prompt.txt, Response, part 2 (Column H)
- Quote: "Append "(documented process; not observed)" where H rests on procedure rather than a practitioner account."
- Cell text:

> Strength — Network monitoring runs continuously under the monitoring standard [POL-ISP §8.1].

### 23. ! Warning: DE.CM-01 is rated Strength without an interview or risk citation. Column H describes practice per interviews and risk responses.

- Finding ID: `a4587d257a4b`
- Layer: Baseline (NIST as written)
- Location: sheet "Current and Target Profile", column H, row 97
- Outcome: DE.CM-01 — Networks and network services are monitored to find potentially adverse events
- Rule: `sp1353-ipd.uc2.strength-practice-source` — A Strength rating cites an interview or risk response
- Source: NIST SP 1353 ipd, Use Case 2 - Full Prompt.txt, Response, part 2 (Column H)
- Quote: "How the outcome is actually performed, per interviews and risk responses."
- Cell text:

> Strength — Network monitoring runs continuously under the monitoring standard [POL-ISP §8.1].

### 24. ! Warning: DE.CM-02 is rated Gap but says 'Interviews did not cover'. Gap means no policy and no practice evidence; silent or thin sources are Undetermined.

- Finding ID: `a3369b2df39e`
- Layer: Baseline (NIST as written)
- Location: sheet "Current and Target Profile", column H, row 98
- Outcome: DE.CM-02 — The physical environment is monitored to find potentially adverse events
- Rule: `sp1353-ipd.uc2.gap-vs-undetermined` — Silent or thin sources are rated Undetermined, not Gap
- Source: NIST SP 1353 ipd, Use Case 2 - Full Prompt.txt, Response, part 2 (Column H, Prefixes)
- Quote: "Undetermined sources silent or too thin to rate"
- Cell text:

> Gap — Interviews did not cover physical monitoring at depots; no information on camera coverage.

### 25. ✕ Error: DE.CM-04 is a CSF 1.1 identifier that CSF 2.0 withdrew: incorporated into DE.CM-01, DE.CM-09 (NIST CSF 2.0 Reference Tool).

- Finding ID: `babde40e7184`
- Layer: Baseline (NIST as written)
- Location: sheet "Current and Target Profile", column A, row 100
- Outcome: DE.CM-04
- Rule: `csf-2.0.core.id-valid` — Outcome ID exists in the CSF 2.0 Core
- Source: NIST Cybersecurity Framework (CSF) 2.0 Core, CSF 2.0 Core: Functions, Categories and Subcategories
- Cell text:

> DE.CM-04

### 26. ✕ Error: DE.CM-04 is not one of the 106 CSF 2.0 subcategory rows; rows may not be added.

- Finding ID: `8c291c5e2828`
- Layer: Baseline (NIST as written)
- Location: sheet "Current and Target Profile", column A, row 100
- Outcome: DE.CM-04
- Rule: `sp1353-ipd.uc2.row-set` — All 106 Subcategories, in template order, none added, dropped or duplicated
- Source: NIST SP 1353 ipd, Use Case 2 - Full Prompt.txt, Response, part 2 (Profile table)
- Quote: "One row per CSF 2.0 Subcategory — all 106, in template order, keyed by ID (GV.OC-01 …). No rows added, dropped, merged, or reordered."
- Cell text:

> DE.CM-04

### 27. ✕ Error: Column H for DE.AE-02 does not start with one of: Strength, Partial, Gap, Undetermined, Not applicable.

- Finding ID: `4024ad73cbf1`
- Layer: Baseline (NIST as written)
- Location: sheet "Current and Target Profile", column H, row 103
- Outcome: DE.AE-02 — Potentially adverse events are analyzed to better understand associated activities
- Rule: `sp1353-ipd.uc2.h-prefix` — Column H starts with Strength, Partial, Gap or Undetermined
- Source: NIST SP 1353 ipd, Use Case 2 - Full Prompt.txt, Response, part 2 (Column H, Prefixes); Context (Assessment scope)
- Quote: "Format: "&lt;Prefix&gt; — &lt;1–2 sentences, ≤40 words&gt;" with citations."
- Cell text:

> Mostly in place — The SOC triages most alerts within the hour [INT-SOC].

### 28. ✕ Error: DE.AE-07 is rated Undetermined but is not in the assumptions & evidence gaps table.

- Finding ID: `3489f35a4ffe`
- Layer: Baseline (NIST as written)
- Location: sheet "Current and Target Profile", column H, row 107
- Outcome: DE.AE-07 — Cyber threat intelligence and other contextual information are integrated into the analysis
- Rule: `sp1353-ipd.uc2.assumptions-cover-flagged-rows` — Every Undetermined or not-observed row appears in the assumptions table
- Source: NIST SP 1353 ipd, Use Case 2 - Full Prompt.txt, Response, part 3 (Assumptions & evidence gaps)
- Quote: "Include every Undetermined row and every row flagged "documented process; not observed.""
- Cell text:

> Undetermined — Sources are silent on this outcome.

### 29. ✕ Error: DE.CM-06 is missing; the table must list all 106 subcategory rows.

- Finding ID: `92c3bd5ce479`
- Layer: Baseline (NIST as written)
- Location: sheet "Current and Target Profile"
- Outcome: DE.CM-06 — External service provider activities and services are monitored to find potentially adverse events
- Rule: `sp1353-ipd.uc2.row-set` — All 106 Subcategories, in template order, none added, dropped or duplicated
- Source: NIST SP 1353 ipd, Use Case 2 - Full Prompt.txt, Response, part 2 (Profile table)
- Quote: "One row per CSF 2.0 Subcategory — all 106, in template order, keyed by ID (GV.OC-01 …). No rows added, dropped, merged, or reordered."

### 30. ✕ Error: RS.MA-02 is out of Core order; it should come before RS.MA-03.

- Finding ID: `e29a3d23a512`
- Layer: Baseline (NIST as written)
- Location: sheet "Current and Target Profile", column A, row 113
- Outcome: RS.MA-02 — Incident reports are triaged and validated
- Rule: `sp1353-ipd.uc2.row-set` — All 106 Subcategories, in template order, none added, dropped or duplicated
- Source: NIST SP 1353 ipd, Use Case 2 - Full Prompt.txt, Response, part 2 (Profile table)
- Quote: "One row per CSF 2.0 Subcategory — all 106, in template order, keyed by ID (GV.OC-01 …). No rows added, dropped, merged, or reordered."
- Cell text:

> RS.MA-02

### 31. ! Warning: Column H for RS.MI-01 reads like a remediation recommendation ('we recommend'), which this use case leaves out.

- Finding ID: `e0f0c4f6c4e1`
- Layer: Baseline (NIST as written)
- Location: sheet "Current and Target Profile", column H, row 125
- Outcome: RS.MI-01 — Incidents are contained
- Rule: `sp1353-ipd.uc2.scope-fence-terms` — G and H avoid tiers, maturity scores, remediation advice and prioritization
- Source: NIST SP 1353 ipd, Use Case 2 - Full Prompt.txt, Objective (Scope fence)
- Quote: "Scope fence: current state only. No target profile, no implementation tiers, no maturity scores, no remediation recommendations, no prioritization."
- Cell text:

> Partial — Containment is manual today; we recommend automating gateway isolation [INT-SOC].

### 32. ✕ Error: Column G (Current Policies, Processes, and Procedures) is blank for RC.CO-04.

- Finding ID: `a6a3e3b4af75`
- Layer: Baseline (NIST as written)
- Location: sheet "Current and Target Profile", column G, row 137
- Outcome: RC.CO-04 — Public updates on incident recovery are shared using approved methods and messaging
- Rule: `sp1353-ipd.uc2.no-blank` — Columns G and H are never blank
- Source: NIST SP 1353 ipd, Use Case 2 - Full Prompt.txt, Response, part 2 (Column H)
- Quote: "No cell may be blank. Use Undetermined rather than guessing."

---

*AI-generated content should always be reviewed by qualified personnel.* (NIST SP 1353 (Initial Public Draft), pp. 3 and 7). This report lists findings against the rules named in each finding. It is an aid to the human reviewer, not a compliance determination.
