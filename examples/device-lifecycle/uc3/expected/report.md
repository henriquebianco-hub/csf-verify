# csf-verify review report

> AI-generated content should always be reviewed by qualified personnel. (NIST SP 1353 (Initial Public Draft), pp. 3 and 7)

This report lists findings against the rules named in each finding. It is an aid to the human reviewer, not a compliance determination.

## Result

**Do not rely on this analysis yet: 17 errors to resolve.**

15 of 137 rows checked have an error. Start with the errors, then read the warnings.

## Summary

- Rows checked: 137 (sheet "Current and Target Profile")
- Rows with an error: 15
- Findings: 32
  - ✕ Error: 17
  - ! Warning: 14
  - i Info: 1
- By layer:
  - Baseline (NIST as written): 29
  - Extension, not NIST guidance: 3
  - AI-assisted, advisory: 0

## Run

| Item | Value |
| --- | --- |
| Tool | csf-verify 1.3.0 |
| Use case | uc3 (full prompt) |
| Profile | csf-2.0 0.3.0 (Baseline (NIST as written)) |
| Profile | privacy-framework-1.0 0.1.0 (Baseline (NIST as written)) |
| Profile | sp1353-ipd.uc3 0.3.0 (Baseline (NIST as written)) |
| CSF Core | 2.0, SHA256 `ce09eff1d6b56e6a47ccb68da52140cf3338ae33f10a28c5ae4df6bfc8c4ac9f` |
| Privacy Framework 1.0 Core | 1.0, SHA256 `c4be4a635e960d564415f9b0060824e9a9a17d9daae01d8dfbaed458b2129e5d` |

| Input | File | SHA256 |
| --- | --- | --- |
| analysis | analysis-uc3.xlsx | `9a667a920e1e842770fe1f5ee118948716b349d414863bd5de32ecb5f39b4540` |
| community-profile | community-profile.xlsx | `48807df53501d3c20a8c7e898cc2d0efaa7f4d18aa6cb27b1e0728b658083c56` |
| org-config | csf-verify.org.yaml | `36cd94ec8a1eb86230f4d68e7816978ff6ab2dd616e04ff7456af0a3037dda2f` |
| records | inventory.csv | `ec24bddf91f8a71146f4347f305251e1dba819a7e3188d363c53afcb7593b822` |
| records | requirements.csv | `fb7737dab40cc5a73860d26704ed6feddf61bfd59ebb5605cafae914e1930818` |

## Findings by Function

| Function | Rows | ✕ Errors | ! Warnings only | i Info only | No findings |
| --- | --- | --- | --- | --- | --- |
| GV Govern | 31 | 2 | 3 | 0 | 26 |
| ID Identify | 21 | 1 | 1 | 0 | 19 |
| PR Protect | 22 | 5 | 3 | 0 | 14 |
| DE Detect | 11 | 2 | 1 | 0 | 8 |
| RS Respond | 13 | 0 | 2 | 0 | 11 |
| RC Recover | 8 | 1 | 0 | 0 | 7 |

Findings about the analysis as a whole (not one row): 1

## Findings

| # | Outcome | Cell | Severity | Layer | Rule | Message |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | — | — | ✕ Error | Baseline | `sp1353-ipd.uc3.assumptions-sections` | The Assumptions & Evidence Gaps sheet does not have section (e), source fitness. |
| 2 | GV.OC-01 | L4 | ! Warning | Baseline | `sp1353-ipd.uc3.l-low-when-unsourced` | Column L for GV.OC-01 is Medium, but no requirement or risk register entry is cited in Column Q and Column S is blank; it is Low unless Column S justifies another value. |
| 3 | GV.OC-01 | H4 | ! Warning | Baseline | `sp1353-ipd.uc3.untouched-columns` | Column H (Current Internal Practices) has content for GV.OC-01; this use case leaves it empty. |
| 4 | GV.OC-02 | N5 | ! Warning | Baseline | `sp1353-ipd.uc3.n-imperative` | Column N for GV.OC-02 does not start with an imperative verb ('The'). |
| 5 | GV.OC-04 | C7 | ✕ Error | Baseline | `sp1353-ipd.uc3.c-values` | Column C for GV.OC-04 does not start with one of: yes, no. |
| 6 | GV.RR-02 | Q19 | ✕ Error | Baseline | `sp1353-ipd.uc3.q-citation-required` | Column Q for GV.RR-02 makes a claim with no citation ID. |
| 7 | GV.PO-01 | N23 | ! Warning | Baseline | `sp1353-ipd.uc3.n-word-limit` | Column N for GV.PO-01 has 59 words; the limit is 55. |
| 8 | ID.AM-02 | N43 | ✕ Error | Baseline | `sp1353-ipd.uc3.n-state` | Column N for ID.AM-02 does not start with one of: Addressed, Partially addressed, Not addressed. |
| 9 | ID.RA-01 | P50 | ! Warning | Baseline | `sp1353-ipd.uc3.p-role-titles` | Column P for ID.RA-01 has a role title of 15 words ('The SOC lead runs the scans every month…'); expected short role titles separated by ','. |
| 10 | ID.RA-01 | P50 | ! Warning | Baseline | `sp1353-ipd.uc3.p-role-titles` | Column P for ID.RA-01 has a role title that contains sentence punctuation. |
| 11 | ID.IM | — | ✕ Error | Baseline | `sp1353-ipd.uc3.row-set` | ID.IM is missing; the table must list all 134 outcome rows. |
| 12 | PR.AA-01 | M66 | ✕ Error | Baseline | `sp1353-ipd.uc3.m-subcategory-blank` | Column M (Target CSF Tier) has content for PR.AA-01; this use case leaves it empty. |
| 13 | PR.AA-03 | Q68 | ! Warning | Baseline | `sp1353-ipd.uc3.q-citation-order` | Column Q for PR.AA-03 lists FSR-AC-01 (requirement) after R-03 (risk); the order is requirement, handbook, risk. |
| 14 | PR.AT-02 | P74 | ✕ Error | Baseline | `sp1353-ipd.uc3.no-blank` | Column P (Target Roles and Responsibilities) is blank for PR.AT-02. |
| 15 | PR.DS-02 | N77 | ✕ Error | Baseline | `sp1353-ipd.uc3.n-no-citations` | Column N for PR.DS-02 contains citations (FSR-DT-01). All citations go in column Q. |
| 16 | PR.DS-11 | Q79 | ! Warning | Baseline | `sp1353-ipd.uc3.q-citation-separator` | Column Q for PR.DS-11 separates FSR-BK-01 and ISP 7.2 with ','; citations are separated by ';'. |
| 17 | PR.PS-02 | L82 | ✕ Error | Baseline | `sp1353-ipd.uc3.mandatory-floor` | PR.PS-02 cites FSR-VM-01 (priority Mandatory), but column L is 'High'. A Mandatory requirement cannot be targeted below Mandatory. |
| 18 | PR.PS-02 | S82 | ✕ Error | Extension | `sp1353-ipd.uc3.records-agree` | PR.PS-02 claims all fleet devices run vendor-supported firmware, but 5 of 24 inventory records disagree (DEV-0001, DEV-0002, DEV-0003, DEV-0004, DEV-0005). |
| 19 | PR.PS-04 | O84 | ! Warning | Baseline | `sp1353-ipd.uc3.o-word-limit` | Column O for PR.PS-04 has 41 words; the limit is 40. |
| 20 | PR.IR-02 | D89 | ✕ Error | Baseline | `sp1353-ipd.uc3.d-when-excluded` | Column D for PR.IR-02 does not give a rationale. Column C says the outcome is not in the profile. |
| 21 | DE | M92 | ✕ Error | Baseline | `sp1353-ipd.uc3.m-values` | Column M for DE does not start with one of: 1, 2, 3, 4. |
| 22 | DE.CM-02 | N95 | ✕ Error | Baseline | `sp1353-ipd.uc3.not-addressed-best-practice` | Column N for DE.CM-02 does not label its target 'Best practice applied:'. A Not addressed row proposes a target only as a labeled best-practice extension. |
| 23 | DE.CM-06 | C97 | ! Warning | Extension | `sp1353-ipd.uc3.community-coverage` | The community profile 'Connected Transit Fleet Community Profile (fictional)' selects DE.CM-06 (priority High), but Column C says 'no', so the Target Profile does not include it. |
| 24 | DE.CM-09 | L98 | ✕ Error | Baseline | `sp1353-ipd.uc3.l-values` | Column L for DE.CM-09 does not start with one of: Mandatory, High, Medium, Low. |
| 25 | RS.MA | M107 | ✕ Error | Baseline | `sp1353-ipd.uc3.m-rollup-filled` | Column M (Target CSF Tier) is blank for RS.MA. |
| 26 | RS.MA-01 | N108 | ! Warning | Baseline | `sp1353-ipd.uc3.tone-terms` | Column N for RS.MA-01 reads like an aspirational verb ('strive to'), which this use case leaves out. |
| 27 | RS.MI-02 | N123 | ! Warning | Baseline | `sp1353-ipd.uc3.best-practice-names-standard` | Column N for RS.MI-02 does not name the standard after 'Best practice applied:'. |
| 28 | RC.CO-04 | N134 | ✕ Error | Baseline | `sp1353-ipd.uc3.assumptions-cover-best-practice` | RC.CO-04 is marked 'Best practice applied:' but is not in the Assumptions & Evidence Gaps sheet. |
| 29 | ID.IM-P2 | B136 | i Info | Baseline | `privacy-framework-1.0.core.text-verbatim` | Outcome text for ID.IM-P2 differs from the Privacy Framework 1.0 Core text (similarity 98%: 'recorded' for 'inventoried'). |
| 30 | CT.DM-P1 | B137 | ! Warning | Baseline | `privacy-framework-1.0.core.text-matches` | Outcome text for CT.DM-P1 differs from the Privacy Framework 1.0 Core text (similarity 48%: 'riders' for 'data elements'; 'see what is stored about them' for 'be accessed for review'). |
| 31 | PR.DS-P9 | A138 | ✕ Error | Baseline | `privacy-framework-1.0.core.id-valid` | PR.DS-P9 looks like a Privacy Framework 1.0 identifier but is not in the Privacy Framework 1.0 Core (mistyped, or from another version). |
| 32 | CT.DP-P2 | — | ! Warning | Extension | `sp1353-ipd.uc3.community-coverage` | The community profile 'Connected Transit Fleet Community Profile (fictional)' selects CT.DP-P2 (priority Moderate), but the Target Profile has no row for it. |

## Finding details

### 1. ✕ Error: The Assumptions & Evidence Gaps sheet does not have section (e), source fitness.

- Finding ID: `82b268c5547a`
- Layer: Baseline (NIST as written)
- Location: sheet "Assumptions & Evidence Gaps"
- Rule: `sp1353-ipd.uc3.assumptions-sections` — The Assumptions & Evidence Gaps sheet has sections (a) to (e)
- Source: NIST SP 1353 ipd, Use Case 3 - Full Prompt.txt, Response 2
- Quote: "**2. On that sheet and summarized in chat**, list:"

### 2. ! Warning: Column L for GV.OC-01 is Medium, but no requirement or risk register entry is cited in Column Q and Column S is blank; it is Low unless Column S justifies another value.

- Finding ID: `94b49f071f6d`
- Layer: Baseline (NIST as written)
- Location: sheet "Current and Target Profile", column L, row 4
- Outcome: GV.OC-01 — The organizational mission is understood and informs cybersecurity risk management
- Rule: `sp1353-ipd.uc3.l-low-when-unsourced` — Target Priority is Low where neither the requirements nor the register speak, unless column S justifies it
- Source: NIST SP 1353 ipd, Use Case 3 - Full Prompt.txt, Objective 2 (Selection rule for Column L)
- Quote: "Where neither source speaks to the outcome, `Low` unless you justify otherwise in the Considerations column (S)."
- Cell text:

> Medium

### 3. ! Warning: Column H (Current Internal Practices) has content for GV.OC-01; this use case leaves it empty.

- Finding ID: `7b65cdaf48c7`
- Layer: Baseline (NIST as written)
- Location: sheet "Current and Target Profile", column H, row 4
- Outcome: GV.OC-01 — The organizational mission is understood and informs cybersecurity risk management
- Rule: `sp1353-ipd.uc3.untouched-columns` — Current-profile columns (E to K) stay untouched
- Source: NIST SP 1353 ipd, Use Case 3 - Full Prompt.txt, Objective 1 (Populate these template columns)
- Quote: "**1. Populate these template columns** (leave all others untouched):"
- Cell text:

> Strength — The CEO reviewed program goals in March 2026.

### 4. ! Warning: Column N for GV.OC-02 does not start with an imperative verb ('The').

- Finding ID: `1ff47706f35b`
- Layer: Baseline (NIST as written)
- Location: sheet "Current and Target Profile", column N, row 5
- Outcome: GV.OC-02 — Internal and external stakeholders are understood, and their needs and expectations regarding cybersecurity risk management are understood and considered
- Rule: `sp1353-ipd.uc3.n-imperative` — Column N is an imperative sentence that starts with a verb
- Source: NIST SP 1353 ipd, Use Case 3 - Full Prompt.txt, Style (Column N)
- Quote: "imperative sentence, ≤ 55 words. Start with a verb"
- Cell text:

> Partially addressed — The security report goes to each transit authority every quarter, including the smaller agencies.

### 5. ✕ Error: Column C for GV.OC-04 does not start with one of: yes, no.

- Finding ID: `d8a2bf6b2922`
- Layer: Baseline (NIST as written)
- Location: sheet "Current and Target Profile", column C, row 7
- Outcome: GV.OC-04 — Critical objectives, capabilities, and services that external stakeholders depend on or expect from the organization are understood and communicated
- Rule: `sp1353-ipd.uc3.c-values` — Column C (Included in Profile?) is yes or no
- Source: NIST SP 1353 ipd, Use Case 3 - Full Prompt.txt, Objective 1 (Column C)
- Quote: "`yes` / `no` — with reasoning in D if `no`"
- Cell text:

> Partly

### 6. ✕ Error: Column Q for GV.RR-02 makes a claim with no citation ID.

- Finding ID: `f1891feb49ff`
- Layer: Baseline (NIST as written)
- Location: sheet "Current and Target Profile", column Q, row 19
- Outcome: GV.RR-02 — Roles, responsibilities, and authorities related to cybersecurity risk management are established, communicated, understood, and enforced
- Rule: `sp1353-ipd.uc3.q-citation-required` — Column Q carries citation keys
- Source: NIST SP 1353 ipd, Use Case 3 - Full Prompt.txt, Style
- Quote: "Source-grounded and traceable. No fabrication."
- Cell text:

> Information Security Policy

### 7. ! Warning: Column N for GV.PO-01 has 59 words; the limit is 55.

- Finding ID: `edc1dfcdd444`
- Layer: Baseline (NIST as written)
- Location: sheet "Current and Target Profile", column N, row 23
- Outcome: GV.PO-01 — Policy for managing cybersecurity risks is established based on organizational context, cybersecurity strategy, and priorities and is communicated and enforced
- Rule: `sp1353-ipd.uc3.n-word-limit` — Column N is at most 55 words
- Source: NIST SP 1353 ipd, Use Case 3 - Full Prompt.txt, Style (Column N)
- Quote: "imperative sentence, ≤ 55 words."
- Cell text:

> Addressed — Publish the Information Security Policy on the intranet, have the Chief Executive Officer approve it, and require every employee and contractor to acknowledge it at onboarding and every year after that, with acknowledgements recorded in the HR system and chased by line managers within thirty days, so that no member of staff works without a current acknowledgement on file.

### 8. ✕ Error: Column N for ID.AM-02 does not start with one of: Addressed, Partially addressed, Not addressed.

- Finding ID: `a8e31ccdb9c3`
- Layer: Baseline (NIST as written)
- Location: sheet "Current and Target Profile", column N, row 43
- Outcome: ID.AM-02 — Inventories of software, services, and systems managed by the organization are maintained
- Rule: `sp1353-ipd.uc3.n-state` — Column N opens with Addressed, Partially addressed or Not addressed
- Source: NIST SP 1353 ipd, Use Case 3 - Full Prompt.txt, Objective 3 (epistemic state)
- Quote: "**3. Assign one epistemic state per row** and make it visible in N:"
- Cell text:

> Record firmware and software versions for every device model, including roadside sensors.

### 9. ! Warning: Column P for ID.RA-01 has a role title of 15 words ('The SOC lead runs the scans every month…'); expected short role titles separated by ','.

- Finding ID: `0a25021a5a4e`
- Layer: Baseline (NIST as written)
- Location: sheet "Current and Target Profile", column P, row 50
- Outcome: ID.RA-01 — Vulnerabilities in assets are identified, validated, and recorded
- Rule: `sp1353-ipd.uc3.p-role-titles` — Column P lists role titles only, comma-separated
- Source: NIST SP 1353 ipd, Use Case 3 - Full Prompt.txt, Style (Column P)
- Quote: "role titles only, comma-separated. No prose."
- Cell text:

> The SOC lead runs the scans every month and reports the results to the CISO.

### 10. ! Warning: Column P for ID.RA-01 has a role title that contains sentence punctuation.

- Finding ID: `5657aea63432`
- Layer: Baseline (NIST as written)
- Location: sheet "Current and Target Profile", column P, row 50
- Outcome: ID.RA-01 — Vulnerabilities in assets are identified, validated, and recorded
- Rule: `sp1353-ipd.uc3.p-role-titles` — Column P lists role titles only, comma-separated
- Source: NIST SP 1353 ipd, Use Case 3 - Full Prompt.txt, Style (Column P)
- Quote: "role titles only, comma-separated. No prose."
- Cell text:

> The SOC lead runs the scans every month and reports the results to the CISO.

### 11. ✕ Error: ID.IM is missing; the table must list all 134 outcome rows.

- Finding ID: `b726c3eafe64`
- Layer: Baseline (NIST as written)
- Location: sheet "Current and Target Profile"
- Outcome: ID.IM — Improvements to organizational cybersecurity risk management processes, procedures and activities are identified across all CSF Functions
- Rule: `sp1353-ipd.uc3.row-set` — All 134 outcomes (Functions, Categories, Subcategories), in Column A order, one row each
- Source: NIST SP 1353 ipd, Use Case 3 - Full Prompt.txt, Objective
- Quote: "Define and justify a target state for every outcome in Column A of the CSF 2.0 core, in Column A order, one row per outcome."

### 12. ✕ Error: Column M (Target CSF Tier) has content for PR.AA-01; this use case leaves it empty.

- Finding ID: `e6fd8987d04f`
- Layer: Baseline (NIST as written)
- Location: sheet "Current and Target Profile", column M, row 66
- Outcome: PR.AA-01 — Identities and credentials for authorized users, services, and hardware are managed by the organization
- Rule: `sp1353-ipd.uc3.m-subcategory-blank` — Column M (Target CSF Tier) is blank on Subcategory rows
- Source: NIST SP 1353 ipd, Use Case 3 - Full Prompt.txt, Objective 1 (Column M)
- Quote: "Functions and Categories only (1–4). Leave blank at Subcategory level"
- Cell text:

> 3

### 13. ! Warning: Column Q for PR.AA-03 lists FSR-AC-01 (requirement) after R-03 (risk); the order is requirement, handbook, risk.

- Finding ID: `f116c974263b`
- Layer: Baseline (NIST as written)
- Location: sheet "Current and Target Profile", column Q, row 68
- Outcome: PR.AA-03 — Users, services, and hardware are authenticated
- Rule: `sp1353-ipd.uc3.q-citation-order` — Column Q lists requirements first, then the handbook, then the risk register
- Source: NIST SP 1353 ipd, Use Case 3 - Full Prompt.txt, Style (Column Q)
- Quote: "citation keys, semicolon-separated, requirements first, then Handbook, then register."
- Cell text:

> R-03; FSR-AC-01; ISP 5.3

### 14. ✕ Error: Column P (Target Roles and Responsibilities) is blank for PR.AT-02.

- Finding ID: `b8741c6809f4`
- Layer: Baseline (NIST as written)
- Location: sheet "Current and Target Profile", column P, row 74
- Outcome: PR.AT-02 — Individuals in specialized roles are provided with awareness and training so that they possess the knowledge and skills to perform relevant tasks with cybersecurity risks in mind
- Rule: `sp1353-ipd.uc3.no-blank` — Columns C, L, N, O, P and Q are filled on every row
- Source: NIST SP 1353 ipd, Use Case 3 - Full Prompt.txt, Response 1 (Deliverable)
- Quote: "a copy of the attached workbook with columns C, D, L, M, N, O, P, Q populated for all 134 outcomes."

### 15. ✕ Error: Column N for PR.DS-02 contains citations (FSR-DT-01). All citations go in column Q.

- Finding ID: `6b6f3d6849ea`
- Layer: Baseline (NIST as written)
- Location: sheet "Current and Target Profile", column N, row 77
- Outcome: PR.DS-02 — The confidentiality, integrity, and availability of data-in-transit are protected
- Rule: `sp1353-ipd.uc3.n-no-citations` — Column N carries no citations; they go in column Q
- Source: NIST SP 1353 ipd, Use Case 3 - Full Prompt.txt, Objective 1 (Column Q); Style (Column N)
- Quote: "**All citations go here, not inline in N**"
- Cell text:

> Addressed — Enforce TLS 1.2 or higher on all device-to-cloud traffic (FSR-DT-01).

### 16. ! Warning: Column Q for PR.DS-11 separates FSR-BK-01 and ISP 7.2 with ','; citations are separated by ';'.

- Finding ID: `1a15c527f4d2`
- Layer: Baseline (NIST as written)
- Location: sheet "Current and Target Profile", column Q, row 79
- Outcome: PR.DS-11 — Backups of data are created, protected, maintained, and tested
- Rule: `sp1353-ipd.uc3.q-citation-separator` — Column Q separates citation keys with semicolons
- Source: NIST SP 1353 ipd, Use Case 3 - Full Prompt.txt, Style (Column Q)
- Quote: "citation keys, semicolon-separated, requirements first, then Handbook, then register. Example: `HCB-CBS-AC-04; HCB-CBS-PS-02; HB AC-2, AC-6.5; R-12`."
- Cell text:

> FSR-BK-01, ISP 7.2; R-08

### 17. ✕ Error: PR.PS-02 cites FSR-VM-01 (priority Mandatory), but column L is 'High'. A Mandatory requirement cannot be targeted below Mandatory.

- Finding ID: `bda840601c0e`
- Layer: Baseline (NIST as written)
- Location: sheet "Current and Target Profile", column L, row 82
- Outcome: PR.PS-02 — Software is maintained, replaced, and removed commensurate with risk
- Rule: `sp1353-ipd.uc3.mandatory-floor` — An outcome citing a Mandatory requirement is targeted at Mandatory
- Source: NIST SP 1353 ipd, Use Case 3 - Full Prompt.txt, Objective 2 (Selection rule for Column L), item 1
- Quote: "a Mandatory requirement cannot be targeted below `Mandatory` regardless of exposure"
- Cell text:

> FSR-VM-01; R-01; R-02

### 18. ✕ Error: PR.PS-02 claims all fleet devices run vendor-supported firmware, but 5 of 24 inventory records disagree (DEV-0001, DEV-0002, DEV-0003, DEV-0004, DEV-0005).

- Finding ID: `b0bc9fae8abc`
- Layer: Extension, not NIST guidance
- Location: sheet "Current and Target Profile", column S, row 82
- Outcome: PR.PS-02 — Software is maintained, replaced, and removed commensurate with risk
- Rule: `sp1353-ipd.uc3.records-agree` — Claims agree with the organization's system of record
- Source: NIST SP 1353 ipd (PDF), pp. 3, 7
- Quote: "AI-generated content should always be reviewed by qualified personnel."
- Cell text:

> FSR-VM-01 (14 days) is stricter than the patch procedure (30 days); the stricter figure governs. All fleet devices run vendor-supported firmware today, so no exception process is needed.

### 19. ! Warning: Column O for PR.PS-04 has 41 words; the limit is 40.

- Finding ID: `0acb3bfafeba`
- Layer: Baseline (NIST as written)
- Location: sheet "Current and Target Profile", column O, row 84
- Outcome: PR.PS-04 — Log records are generated and made available for continuous monitoring
- Rule: `sp1353-ipd.uc3.o-word-limit` — Column O is at most 40 words
- Source: NIST SP 1353 ipd, Use Case 3 - Full Prompt.txt, Style (Column O)
- Quote: "observable, testable practice, ≤ 40 words."
- Cell text:

> The central log platform holds platform and gateway security events going back thirteen months, and a quarterly sample of closed investigations confirms that all the events each investigation needed were still available, searchable and complete when the investigators asked for them.

### 20. ✕ Error: Column D for PR.IR-02 does not give a rationale. Column C says the outcome is not in the profile.

- Finding ID: `94e2b89d019c`
- Layer: Baseline (NIST as written)
- Location: sheet "Current and Target Profile", column D, row 89
- Outcome: PR.IR-02 — The organization's technology assets are protected from environmental threats
- Rule: `sp1353-ipd.uc3.d-when-excluded` — A row excluded from the profile gives its reasoning in column D
- Source: NIST SP 1353 ipd, Use Case 3 - Full Prompt.txt, Objective 1 (Column C)
- Quote: "`yes` / `no` — with reasoning in D if `no`"

### 21. ✕ Error: Column M for DE does not start with one of: 1, 2, 3, 4.

- Finding ID: `12844b961bea`
- Layer: Baseline (NIST as written)
- Location: sheet "Current and Target Profile", column M, row 92
- Outcome: DE — Possible cybersecurity attacks and compromises are found and analyzed
- Rule: `sp1353-ipd.uc3.m-values` — Column M (Target CSF Tier) is 1, 2, 3 or 4
- Source: NIST SP 1353 ipd, Use Case 3 - Full Prompt.txt, Objective 1 (Column M)
- Quote: "Functions and Categories only (1–4). Leave blank at Subcategory level"
- Cell text:

> Tier 3

### 22. ✕ Error: Column N for DE.CM-02 does not label its target 'Best practice applied:'. A Not addressed row proposes a target only as a labeled best-practice extension.

- Finding ID: `20ddedf1494f`
- Layer: Baseline (NIST as written)
- Location: sheet "Current and Target Profile", column N, row 95
- Outcome: DE.CM-02 — The physical environment is monitored to find potentially adverse events
- Rule: `sp1353-ipd.uc3.not-addressed-best-practice` — A Not addressed row proposes its target only as "Best practice applied:"
- Source: NIST SP 1353 ipd, Use Case 3 - Full Prompt.txt, Objective 3 (Not addressed)
- Quote: "Only then propose a target, and only prefixed `Best practice applied:` with the standard named."
- Cell text:

> Not addressed — the sources set no target. Install camera coverage at every depot.

### 23. ! Warning: The community profile 'Connected Transit Fleet Community Profile (fictional)' selects DE.CM-06 (priority High), but Column C says 'no', so the Target Profile does not include it.

- Finding ID: `3a953cc072cd`
- Layer: Extension, not NIST guidance
- Location: sheet "Current and Target Profile", column C, row 97
- Outcome: DE.CM-06 — External service provider activities and services are monitored to find potentially adverse events
- Rule: `sp1353-ipd.uc3.community-coverage` — Every outcome the community profile selects is in the Target Profile (column C yes)
- Source: NIST CSF 2.0 Community Profile template (draft), CSF_2-0_community_profile_template_draft.xlsx, Column Descriptions sheet, Priority
- Quote: "Recommended; the relative priority of the CSF outcome within the context of this Profile. Any possible value can be specified, such as Yes/No, Low/Moderate/High, 1/2/3/4/5, or rankings (1, 2, 3…)."
- Cell text:

> no

### 24. ✕ Error: Column L for DE.CM-09 does not start with one of: Mandatory, High, Medium, Low.

- Finding ID: `e829111fb17f`
- Layer: Baseline (NIST as written)
- Location: sheet "Current and Target Profile", column L, row 98
- Outcome: DE.CM-09 — Computing hardware and software, runtime environments, and their data are monitored to find potentially adverse events
- Rule: `sp1353-ipd.uc3.l-values` — Column L (Target Priority) is Mandatory, High, Medium or Low
- Source: NIST SP 1353 ipd, Use Case 3 - Full Prompt.txt, Objective 1 (Column L)
- Quote: "`Mandatory` / `High` / `Medium` / `Low` — see selection rule below"
- Cell text:

> Critical

### 25. ✕ Error: Column M (Target CSF Tier) is blank for RS.MA.

- Finding ID: `65fc1468c55b`
- Layer: Baseline (NIST as written)
- Location: sheet "Current and Target Profile", column M, row 107
- Outcome: RS.MA — Responses to detected cybersecurity incidents are managed
- Rule: `sp1353-ipd.uc3.m-rollup-filled` — Column M (Target CSF Tier) is set on every Function and Category row
- Source: NIST SP 1353 ipd, Use Case 3 - Full Prompt.txt, Style (Function and Category rows)
- Quote: "Set Target CSF Tier here."

### 26. ! Warning: Column N for RS.MA-01 reads like an aspirational verb ('strive to'), which this use case leaves out.

- Finding ID: `ee258ee4c987`
- Layer: Baseline (NIST as written)
- Location: sheet "Current and Target Profile", column N, row 108
- Outcome: RS.MA-01 — The incident response plan is executed in coordination with relevant third parties once an incident is declared
- Rule: `sp1353-ipd.uc3.tone-terms` — Columns N and O avoid aspirational verbs and hedging
- Source: NIST SP 1353 ipd, Use Case 3 - Full Prompt.txt, Tone
- Quote: "No hedging, no marketing language, no aspirational verbs ("strive to," "endeavour")."
- Cell text:

> Addressed — Activate the incident response plan for every P1 or P2 incident and strive to name an incident commander within 30 minutes.

### 27. ! Warning: Column N for RS.MI-02 does not name the standard after 'Best practice applied:'.

- Finding ID: `0f68bc9bb96c`
- Layer: Baseline (NIST as written)
- Location: sheet "Current and Target Profile", column N, row 123
- Outcome: RS.MI-02 — Incidents are eradicated
- Rule: `sp1353-ipd.uc3.best-practice-names-standard` — "Best practice applied:" names the standard applied
- Source: NIST SP 1353 ipd, Use Case 3 - Full Prompt.txt, Objective 3 (Not addressed)
- Quote: "Only then propose a target, and only prefixed `Best practice applied:` with the standard named."
- Cell text:

> Not addressed — the sources set no eradication target. Best practice applied: Reimage affected gateways from a known-good firmware image.

### 28. ✕ Error: RC.CO-04 is marked 'Best practice applied:' but is not in the Assumptions & Evidence Gaps sheet.

- Finding ID: `4edb51411f36`
- Layer: Baseline (NIST as written)
- Location: sheet "Current and Target Profile", column N, row 134
- Outcome: RC.CO-04 — Public updates on incident recovery are shared using approved methods and messaging
- Rule: `sp1353-ipd.uc3.assumptions-cover-best-practice` — Every row that applies best practice appears on the Assumptions & Evidence Gaps sheet
- Source: NIST SP 1353 ipd, Use Case 3 - Full Prompt.txt, Response 2 (a)
- Quote: "**(a) No explicit target in the sources** — outcomes where the requirements/register defined nothing and best practice was applied."
- Cell text:

> Not addressed — the sources set no target for this outcome. Best practice applied: Define, approve and document a target for this outcome under NIST CSF 2.0 and NIST SP 800-53 Rev. 5.

### 29. i Info: Outcome text for ID.IM-P2 differs from the Privacy Framework 1.0 Core text (similarity 98%: 'recorded' for 'inventoried').

- Finding ID: `03d2e6300f3d`
- Layer: Baseline (NIST as written)
- Location: sheet "Current and Target Profile", column B, row 136
- Outcome: ID.IM-P2 — Owners or operators (e.g., the organization or third parties such as service providers, partners, customers, and developers) and their roles with respect to the systems/products/services and components (e.g., internal or external) that process data are inventoried.
- Rule: `privacy-framework-1.0.core.text-verbatim` — Outcome text is the Privacy Framework 1.0 Core text word for word
- Source: NIST Privacy Framework: A Tool for Improving Privacy Through Enterprise Risk Management, Version 1.0, Privacy Framework Core (Appendix A): outcome statements
- Cell text:

> Owners or operators (e.g., the organization or third parties such as service providers, partners, customers, and developers) and their roles with respect to the systems/products/services and components (e.g., internal or external) that process data are recorded.

### 30. ! Warning: Outcome text for CT.DM-P1 differs from the Privacy Framework 1.0 Core text (similarity 48%: 'riders' for 'data elements'; 'see what is stored about them' for 'be accessed for review').

- Finding ID: `0398b5307822`
- Layer: Baseline (NIST as written)
- Location: sheet "Current and Target Profile", column B, row 137
- Outcome: CT.DM-P1 — Data elements can be accessed for review.
- Rule: `privacy-framework-1.0.core.text-matches` — Outcome text matches the Privacy Framework 1.0 Core
- Source: NIST Privacy Framework: A Tool for Improving Privacy Through Enterprise Risk Management, Version 1.0, Privacy Framework Core (Appendix A): outcome statements
- Cell text:

> Riders can see what is stored about them.

### 31. ✕ Error: PR.DS-P9 looks like a Privacy Framework 1.0 identifier but is not in the Privacy Framework 1.0 Core (mistyped, or from another version).

- Finding ID: `12bad61f75e4`
- Layer: Baseline (NIST as written)
- Location: sheet "Current and Target Profile", column A, row 138
- Outcome: PR.DS-P9
- Rule: `privacy-framework-1.0.core.id-valid` — Privacy Framework ID exists in the Privacy Framework 1.0 Core
- Source: NIST Privacy Framework: A Tool for Improving Privacy Through Enterprise Risk Management, Version 1.0, Privacy Framework Core (Appendix A): Functions, Categories and Subcategories
- Cell text:

> PR.DS-P9

### 32. ! Warning: The community profile 'Connected Transit Fleet Community Profile (fictional)' selects CT.DP-P2 (priority Moderate), but the Target Profile has no row for it.

- Finding ID: `493e0e919bd4`
- Layer: Extension, not NIST guidance
- Location: sheet "Current and Target Profile"
- Outcome: CT.DP-P2 — Data are processed to limit the identification of individuals (e.g., de-identification privacy techniques, tokenization).
- Rule: `sp1353-ipd.uc3.community-coverage` — Every outcome the community profile selects is in the Target Profile (column C yes)
- Source: NIST CSF 2.0 Community Profile template (draft), CSF_2-0_community_profile_template_draft.xlsx, Column Descriptions sheet, Priority
- Quote: "Recommended; the relative priority of the CSF outcome within the context of this Profile. Any possible value can be specified, such as Yes/No, Low/Moderate/High, 1/2/3/4/5, or rankings (1, 2, 3…)."

---

*AI-generated content should always be reviewed by qualified personnel.* (NIST SP 1353 (Initial Public Draft), pp. 3 and 7). This report lists findings against the rules named in each finding. It is an aid to the human reviewer, not a compliance determination.
