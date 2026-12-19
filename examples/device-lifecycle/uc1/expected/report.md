# csf-verify review report

> AI-generated content should always be reviewed by qualified personnel. (NIST SP 1353 (Initial Public Draft), pp. 3 and 7)

This report lists findings against the rules named in each finding. It is an aid to the human reviewer, not a compliance determination.

## Result

**Do not rely on this analysis yet: 9 errors to resolve.**

6 of 7 Categories checked have an error. Start with the errors, then read the warnings.

## Summary

- Rows checked: 7 (sheet "3. GV evaluation")
- Rows with an error: 6
- Findings: 13
  - ✕ Error: 9
  - ! Warning: 4
  - i Info: 0
- By layer:
  - Baseline (NIST as written): 13
  - Extension, not NIST guidance: 0
  - AI-assisted, advisory: 0

## Run

| Item | Value |
| --- | --- |
| Tool | csf-verify 1.3.0 |
| Use case | uc1 (full prompt) |
| Profile | csf-2.0 0.3.0 (Baseline (NIST as written)) |
| Profile | privacy-framework-1.0 0.1.0 (Baseline (NIST as written)) |
| Profile | sp1353-ipd.uc1 0.1.0 (Baseline (NIST as written)) |
| CSF Core | 2.0, SHA256 `ce09eff1d6b56e6a47ccb68da52140cf3338ae33f10a28c5ae4df6bfc8c4ac9f` |
| Privacy Framework 1.0 Core | 1.0, SHA256 `c4be4a635e960d564415f9b0060824e9a9a17d9daae01d8dfbaed458b2129e5d` |

| Input | File | SHA256 |
| --- | --- | --- |
| analysis | analysis-uc1.docx | `1f102d722f391d3df3c7041f42e0eef9d5c9b307f11424aad813c9b885cffb2c` |
| org-config | csf-verify.org.yaml | `0d83352ad87bc1a604ae4390e64179564640024c7e59eb3bb75c9ac2e25a4e6c` |
| source | device-lifecycle-standard.md | `f23d24203bb6d8ceccae3aa6e1eee6a611446f0eae58a493c2c18b40a6ea4bf3` |
| source | information-security-policy.md | `acc97aad25c0191e7c7d6c4e13e281ec2773cae360a1e2ed78a83ec6096e3674` |
| source | risk-register.csv | `f8d8a0afb2465163f391429f6e826a53fea4af6cb24576f6e10fd23c19f0b214` |

Categories checked: 7
Findings about the report as a whole: 4

## Findings

| # | Outcome | Where | Severity | Layer | Rule | Message |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | — | — | ✕ Error | Baseline | `sp1353-ipd.uc1.scope-statements` | The scope and evidence base section does not state the non-prescriptive limitation (no remediation advice). |
| 2 | — | — | ! Warning | Baseline | `sp1353-ipd.uc1.breakdown-topics` | The governance breakdowns section does not cover supply chain. |
| 3 | — | — | ! Warning | Baseline | `sp1353-ipd.uc1.matrix-legend` | The status matrix appendix does not define Misaligned in a legend. |
| 4 | — | — | ! Warning | Baseline | `sp1353-ipd.uc1.no-remediation` | Section '5. Governance risk implications' reads like a recommendation ('recommend'), which this use case leaves out. |
| 5 | GV.OC | Evidence | ✕ Error | Baseline | `sp1353-ipd.uc1.citations-exist` | The supporting evidence for GV.OC: 'Information Security Policy §2.7' cites section 2.7, which information-security-policy.md does not have. |
| 6 | GV.OC | Evidence | ✕ Error | Baseline | `sp1353-ipd.uc1.citations-exist` | The supporting evidence for GV.OC: 'R-11' does not appear in any source file. |
| 7 | GV.RM | Evidence | ! Warning | Baseline | `sp1353-ipd.uc1.no-maturity` | The supporting evidence for GV.RM reads like a maturity score ('maturity level'), which this use case leaves out. |
| 8 | GV.PO | Evidence | ✕ Error | Baseline | `sp1353-ipd.uc1.evidence-cited` | The supporting evidence for GV.PO makes a claim with no citation ID. |
| 9 | GV.RR | — | ✕ Error | Baseline | `sp1353-ipd.uc1.category-set` | GV.RR is out of Core order; it should come before GV.PO. |
| 10 | GV.OV | Status | ✕ Error | Baseline | `sp1353-ipd.uc1.status-vocabulary` | The status for GV.OV does not start with one of: Aligned, Partial, Misaligned, Not addressed. |
| 11 | GV.SC | Evidence | ✕ Error | Baseline | `sp1353-ipd.uc1.not-addressed-uncited` | GV.SC is rated Not addressed but cites Information Security Policy §9.1, Device Lifecycle Standard §2.3, Device Lifecycle Standard §6.1, R-01, R-02. Not addressed means absent from all three artifacts, so a citation contradicts it. |
| 12 | GV.RR | Status | ✕ Error | Baseline | `sp1353-ipd.uc1.matrix-agrees` | The status matrix gives GV.RR the status 'Aligned', but its subsection ('3. GV evaluation') says 'Partial'. |
| 13 | ID.RA | — | ✕ Error | Baseline | `sp1353-ipd.uc1.category-set` | ID.RA is not one of the 6 CSF 2.0 GV category subsections; subsections may not be added. |

## Finding details

### 1. ✕ Error: The scope and evidence base section does not state the non-prescriptive limitation (no remediation advice).

- Finding ID: `e95c63078809`
- Layer: Baseline (NIST as written)
- Location: Section "1. Scope and evidence base"
- Rule: `sp1353-ipd.uc1.scope-statements` — The scope states the consistency axis and the non-prescriptive limitation
- Source: NIST SP 1353 ipd, Use Case 1 - Full Prompt.txt, Response, section 1
- Quote: "including an explicit statement of the consistency axis and the non-prescriptive limitation."

### 2. ! Warning: The governance breakdowns section does not cover supply chain.

- Finding ID: `937152dd57fb`
- Layer: Baseline (NIST as written)
- Location: Section "4. Governance breakdowns"
- Rule: `sp1353-ipd.uc1.breakdown-topics` — The breakdowns cover all five areas the prompt names
- Source: NIST SP 1353 ipd, Use Case 1 - Full Prompt.txt, Response, section 4
- Quote: "Governance breakdowns: policy vs. strategy, risk appetite, accountability, oversight, supply chain."

### 3. ! Warning: The status matrix appendix does not define Misaligned in a legend.

- Finding ID: `e4c0dba865bf`
- Layer: Baseline (NIST as written)
- Location: Section "6. Appendix: status matrix"
- Rule: `sp1353-ipd.uc1.matrix-legend` — The appendix has a legend defining each status
- Source: NIST SP 1353 ipd, Use Case 1 - Full Prompt.txt, Response, section 6
- Quote: "with a legend defining each status on the consistency axis."

### 4. ! Warning: Section '5. Governance risk implications' reads like a recommendation ('recommend'), which this use case leaves out.

- Finding ID: `9bd4958866bb`
- Layer: Baseline (NIST as written)
- Location: Section "5. Governance risk implications"
- Rule: `sp1353-ipd.uc1.no-remediation` — No remediation advice, target states or priorities
- Source: NIST SP 1353 ipd, Use Case 1 - Full Prompt.txt, Style
- Quote: "Do not recommend remediation, propose target states, or assign priorities"
- Text:

> We recommend that the Chief Executive Officer formally accept or fund Risk register R-01.

### 5. ✕ Error: The supporting evidence for GV.OC: 'Information Security Policy §2.7' cites section 2.7, which information-security-policy.md does not have.

- Finding ID: `1326736d7380`
- Layer: Baseline (NIST as written)
- Location: Section "3. GV evaluation", Evidence
- Outcome: GV.OC — The circumstances - mission, stakeholder expectations, dependencies, and legal, regulatory, and contractual requirements - surrounding the organization's cybersecurity risk management decisions are understood
- Rule: `sp1353-ipd.uc1.citations-exist` — Cited sections, controls and risks exist in the source documents
- Source: NIST SP 1353 ipd, Use Case 1 - Full Prompt.txt, Audience
- Quote: "parties who may need to verify each finding against source artifacts"
- Text:

> Information Security Policy §2.1 ties the security program to the mission of keeping transit fleets connected and safe, and Information Security Policy §2.7 keeps a register of legal, regulatory and contractual obligations. Device Lifecycle Standard §2.2 names the cloud telematics platform as a critical dependency, and Risk register R-11 treats its outage as a risk. The three artifacts describe the same context.

### 6. ✕ Error: The supporting evidence for GV.OC: 'R-11' does not appear in any source file.

- Finding ID: `1ada40f3902e`
- Layer: Baseline (NIST as written)
- Location: Section "3. GV evaluation", Evidence
- Outcome: GV.OC — The circumstances - mission, stakeholder expectations, dependencies, and legal, regulatory, and contractual requirements - surrounding the organization's cybersecurity risk management decisions are understood
- Rule: `sp1353-ipd.uc1.citations-exist` — Cited sections, controls and risks exist in the source documents
- Source: NIST SP 1353 ipd, Use Case 1 - Full Prompt.txt, Audience
- Quote: "parties who may need to verify each finding against source artifacts"
- Text:

> Information Security Policy §2.1 ties the security program to the mission of keeping transit fleets connected and safe, and Information Security Policy §2.7 keeps a register of legal, regulatory and contractual obligations. Device Lifecycle Standard §2.2 names the cloud telematics platform as a critical dependency, and Risk register R-11 treats its outage as a risk. The three artifacts describe the same context.

### 7. ! Warning: The supporting evidence for GV.RM reads like a maturity score ('maturity level'), which this use case leaves out.

- Finding ID: `2a56cb1e4af2`
- Layer: Baseline (NIST as written)
- Location: Section "3. GV evaluation", Evidence
- Outcome: GV.RM — The organization's priorities, constraints, risk tolerance and appetite statements, and assumptions are established, communicated, and used to support operational risk decisions
- Rule: `sp1353-ipd.uc1.no-maturity` — No maturity scores, tiers or benchmarks
- Source: NIST SP 1353 ipd, Use Case 1 - Full Prompt.txt, Style
- Quote: "No maturity scoring, no tiering, no benchmarking unless a benchmark is supplied in the artifacts."
- Text:

> Information Security Policy §3.2 states the risk appetite only as an outage limit of four hours, and Information Security Policy §3.3 requires a likelihood and impact rating for every risk. The risk register records neither ratings nor appetite thresholds for any entry (Risk register R-01 to Risk register R-08), so Information Security Policy §3.4, which applies to risks rated above the appetite, cannot be applied to any of them.
> Overall the Category sits at maturity level 2 of 5.

### 8. ✕ Error: The supporting evidence for GV.PO makes a claim with no citation ID.

- Finding ID: `746b46e257eb`
- Layer: Baseline (NIST as written)
- Location: Section "3. GV evaluation", Evidence
- Outcome: GV.PO — Organizational cybersecurity policy is established, communicated, and enforced
- Rule: `sp1353-ipd.uc1.evidence-cited` — Evidence cites document and locator
- Source: NIST SP 1353 ipd, Use Case 1 - Full Prompt.txt, Style
- Quote: "Every evidentiary claim must cite its source by document and locator"
- Text:

> The policy sets publication, acknowledgement and annual review for all security policies, but the device standard hands end-of-support decisions to a procedure that is not among the three artifacts, so the policy chain for end of life does not resolve within the evidence base.

### 9. ✕ Error: GV.RR is out of Core order; it should come before GV.PO.

- Finding ID: `58b81eeae624`
- Layer: Baseline (NIST as written)
- Location: Section "3. GV evaluation"
- Outcome: GV.RR — Cybersecurity roles, responsibilities, and authorities to foster accountability, performance assessment, and continuous improvement are established and communicated
- Rule: `sp1353-ipd.uc1.category-set` — The six GV Categories, in order, none added, dropped or repeated
- Source: NIST SP 1353 ipd, Use Case 1 - Full Prompt.txt, Context
- Quote: "The GOVERN function comprises exactly these six categories. Cover all six, in this order, and introduce no others:"

### 10. ✕ Error: The status for GV.OV does not start with one of: Aligned, Partial, Misaligned, Not addressed.

- Finding ID: `c09a637f325f`
- Layer: Baseline (NIST as written)
- Location: Section "3. GV evaluation", Status
- Outcome: GV.OV — Results of organization-wide cybersecurity risk management activities and performance are used to inform, improve, and adjust the risk management strategy
- Rule: `sp1353-ipd.uc1.status-vocabulary` — Status is one of Aligned, Partial, Misaligned or Not addressed
- Source: NIST SP 1353 ipd, Use Case 1 - Full Prompt.txt, Response, section 3
- Quote: "Status: Aligned / Partial / Misaligned / Not addressed"
- Text:

> Mostly aligned

### 11. ✕ Error: GV.SC is rated Not addressed but cites Information Security Policy §9.1, Device Lifecycle Standard §2.3, Device Lifecycle Standard §6.1, R-01, R-02. Not addressed means absent from all three artifacts, so a citation contradicts it.

- Finding ID: `8744447f4a54`
- Layer: Baseline (NIST as written)
- Location: Section "3. GV evaluation", Evidence
- Outcome: GV.SC — Cyber supply chain risk management processes are identified, established, managed, monitored, and improved by organizational stakeholders
- Rule: `sp1353-ipd.uc1.not-addressed-uncited` — A Category that is Not addressed cites no artifact
- Source: NIST SP 1353 ipd, Use Case 1 - Full Prompt.txt, Response, status definitions
- Quote: "Not addressed — absent from all three artifacts"
- Text:

> Information Security Policy §9.1 places supplier security under a program run by Procurement, while Device Lifecycle Standard §2.3 has Fleet Operations and Procurement rank device and firmware suppliers together. Device Lifecycle Standard §6.1 requires 12 months' notice before end of support, yet Risk register R-01 records LX-200 firmware already past vendor support, and Risk register R-02 records open patch delays from a sensor vendor.

### 12. ✕ Error: The status matrix gives GV.RR the status 'Aligned', but its subsection ('3. GV evaluation') says 'Partial'.

- Finding ID: `5ca7063181da`
- Layer: Baseline (NIST as written)
- Location: Section "6. Appendix: status matrix", Status
- Outcome: GV.RR — Cybersecurity roles, responsibilities, and authorities to foster accountability, performance assessment, and continuous improvement are established and communicated
- Rule: `sp1353-ipd.uc1.matrix-agrees` — The status matrix lists the six Categories with the statuses of section 3
- Source: NIST SP 1353 ipd, Use Case 1 - Full Prompt.txt, Response, section 6
- Quote: "one-page status matrix: category, status, basis"
- Text:

> Aligned

### 13. ✕ Error: ID.RA is not one of the 6 CSF 2.0 GV category subsections; subsections may not be added.

- Finding ID: `1a32692dfbbd`
- Layer: Baseline (NIST as written)
- Location: Section "3. GV evaluation"
- Outcome: ID.RA — The cybersecurity risk to the organization, assets, and individuals is understood by the organization
- Rule: `sp1353-ipd.uc1.category-set` — The six GV Categories, in order, none added, dropped or repeated
- Source: NIST SP 1353 ipd, Use Case 1 - Full Prompt.txt, Context
- Quote: "The GOVERN function comprises exactly these six categories. Cover all six, in this order, and introduce no others:"

---

*AI-generated content should always be reviewed by qualified personnel.* (NIST SP 1353 (Initial Public Draft), pp. 3 and 7). This report lists findings against the rules named in each finding. It is an aid to the human reviewer, not a compliance determination.
