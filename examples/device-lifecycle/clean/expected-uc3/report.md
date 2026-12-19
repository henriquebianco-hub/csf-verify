# csf-verify review report

> AI-generated content should always be reviewed by qualified personnel. (NIST SP 1353 (Initial Public Draft), pp. 3 and 7)

This report lists findings against the rules named in each finding. It is an aid to the human reviewer, not a compliance determination.

## Result

**No errors or warnings from the checks that ran.**

This does not show that every row is right, and it is not a compliance determination. A qualified reviewer still reads the analysis.

## Summary

- Rows checked: 134 (sheet "Current and Target Profile")
- Rows with an error: 0
- Findings: 0
  - ✕ Error: 0
  - ! Warning: 0
  - i Info: 0
- By layer:
  - Baseline (NIST as written): 0
  - Extension, not NIST guidance: 0
  - AI-assisted, advisory: 0

## Run

| Item | Value |
| --- | --- |
| Tool | csf-verify 1.1.0 |
| Use case | uc3 (full prompt) |
| Profile | csf-2.0 0.2.0 (Baseline (NIST as written)) |
| Profile | sp1353-ipd.uc3 0.2.0 (Baseline (NIST as written)) |
| CSF Core | 2.0, SHA256 `ce09eff1d6b56e6a47ccb68da52140cf3338ae33f10a28c5ae4df6bfc8c4ac9f` |

| Input | File | SHA256 |
| --- | --- | --- |
| analysis | analysis-uc3-clean.xlsx | `ce9bac320af594b5bbf4c88439e18c1249054e734c91adcbf7fe50747751ff6e` |
| community-profile | community-profile.xlsx | `3d17d28257058dbac689779383d0ce964234d7dd20c41f3f3b1b5811e2f9920c` |
| org-config | csf-verify.org.yaml | `36cd94ec8a1eb86230f4d68e7816978ff6ab2dd616e04ff7456af0a3037dda2f` |
| records | inventory.csv | `ec24bddf91f8a71146f4347f305251e1dba819a7e3188d363c53afcb7593b822` |
| records | requirements.csv | `fb7737dab40cc5a73860d26704ed6feddf61bfd59ebb5605cafae914e1930818` |

## Findings by Function

| Function | Rows | ✕ Errors | ! Warnings only | i Info only | No findings |
| --- | --- | --- | --- | --- | --- |
| GV Govern | 31 | 0 | 0 | 0 | 31 |
| ID Identify | 21 | 0 | 0 | 0 | 21 |
| PR Protect | 22 | 0 | 0 | 0 | 22 |
| DE Detect | 11 | 0 | 0 | 0 | 11 |
| RS Respond | 13 | 0 | 0 | 0 | 13 |
| RC Recover | 8 | 0 | 0 | 0 | 8 |

## Findings

No findings.
---

*AI-generated content should always be reviewed by qualified personnel.* (NIST SP 1353 (Initial Public Draft), pp. 3 and 7). This report lists findings against the rules named in each finding. It is an aid to the human reviewer, not a compliance determination.
