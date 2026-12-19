# CSF 2.0 Community Profiles

NIST lists 16 [CSF 2.0 Community Profiles](https://www.nist.gov/cyberframework/csf-20-profiles):
baselines of CSF outcomes that a sector or technology community agrees on, which an organization
can start its own Target Profile from. They are not separate versions of the CSF. The ones built
on CSF 2.0 pick and prioritize outcomes from the same Core, with the same 106 subcategory IDs and
the same outcome text, and add sector guidance next to each one.

So an analysis built from one of them is checked like any other: csf-verify's Core checks (valid
IDs, matching outcome text) apply unchanged. With `--community-profile`, csf-verify also checks
that a Use Case 3 Target Profile includes every outcome the community profile selects (below).

## Checking a Target Profile against its community profile

NIST publishes a
[draft CSF 2.0 Community Profile template](https://www.nccoe.nist.gov/sites/default/files/2024-06/CSF_2-0_community_profile_template_draft.xlsx)
(a supplement to [NIST CSWP 32](https://csrc.nist.gov/pubs/cswp/32/nist-csf-20-a-guide-to-creating-community-profiles/ipd),
*A Guide to Creating Community Profiles*). A copy, with its SHA256, is pinned in
[`reference/nist-csf-2.0-community-profile/`](https://github.com/henriquebianco-hub/csf-verify/tree/main/reference/nist-csf-2.0-community-profile).
Its "Community Profile" sheet lists all 134 CSF 2.0 outcomes; the community fills in a Priority
(and a Rationale) for the ones it selects. The template allows "any possible value ... such as
Yes/No, Low/Moderate/High, 1/2/3/4/5, or rankings".

```bash
csf-verify check target-profile.xlsx --use-case uc3 \
  --community-profile community-profile.xlsx --org-config csf-verify.org.yaml --out report
```

How csf-verify reads it:

- **Selected outcomes.** When any row has a Priority, an outcome is selected when its Priority is
  filled and is not "No" (the template's Yes/No example) or "Not included" (the Included/Not
  Included schema in CSWP 32). When no row has one, the file is read as a plain list and every
  outcome on it is selected, so a CSV with a single "CSF 2.0 Core" column of outcome IDs works too.
- **Covered.** A selected outcome is covered when the Target Profile has its row and column C
  (Included in Profile?) says yes. Each one that is not is a warning, with the community priority:
  "The community profile 'Connected Transit Fleet Community Profile (fictional)' selects DE.CM-06
  (priority High), but Column C says 'no', so the Target Profile does not include it."
- **Privacy Framework outcomes** (since 1.3). NIST Privacy Framework 1.0 outcomes that a
  community profile selects, such as the Genomic Data profile's `ID.IM-P1`, are checked the same
  way: the Target Profile needs a row for each, with column C yes. See
  [Privacy Framework outcomes](#privacy-framework-outcomes) below.
- **Other catalogs.** Outcome IDs in neither the CSF 2.0 Core nor the Privacy Framework 1.0 Core
  (CSF 1.1 IDs, an organization's own) are named in one finding and not checked.
- **The name** comes from the template's Profile Metadata sheet ("Community Profile Name"), else
  the file name.

The rule is `sp1353-ipd.uc3.community-coverage` (and its abbreviated-prompt twin). It is labeled
"Extension, not NIST guidance": NIST's SP 1353 prompts do not mention community profiles, and the
template does not say how a Target Profile must use one. It is a warning, not an error, because an
organization may leave out a community outcome on purpose; column D should then say why.

Only the template's layout is read. Most published community profiles are PDFs or their own
spreadsheets (see the review below); to check against one, copy its selected outcome IDs (and
priorities) into the template or into a CSV with "CSF 2.0 Core" and "Priority" columns.

The UC3 example (`csf-verify demo --use-case uc3`) includes a fictional community profile made from
the template, and the planted mistake `DE.CM-06` shows the finding. Like the Genomic Data profile,
that community profile also selects four Privacy Framework outcomes, and the planted mistake
`CT.DP-P2` (no row in the Target Profile) shows the same finding for one of them.

## Privacy Framework outcomes

Since 1.3, csf-verify bundles the [NIST Privacy Framework 1.0](https://doi.org/10.6028/NIST.CSWP.01162020)
Core next to the CSF 2.0 Core: 5 Functions, 18 Categories and 100 Subcategories with their text,
built from NIST's export in the Cybersecurity and Privacy Reference Tool and pinned with its SHA256
in [`reference/nist-privacy-framework-1.0/`](https://github.com/henriquebianco-hub/csf-verify/tree/main/reference/nist-privacy-framework-1.0).
Every report names the snapshot and its SHA256.

A row whose ID has the Privacy Framework shape (`ID-P`, `ID.IM-P`, `ID.IM-P1`) is checked against
the Privacy Framework Core instead of the CSF Core, by the always-on
[`privacy-framework-1.0`](../rules/privacy-framework-1.0.md) rules:

- **The ID exists** (error). `ID.IM-P1` passes; `PR.DS-P9` is reported as not in the Privacy
  Framework 1.0 Core. It is no longer a CSF Core ID error.
- **The outcome text matches** (warning under 90% similar) and **is word for word** (info),
  the same comparison as for CSF outcomes.
- **Community coverage.** A Privacy Framework outcome the community profile selects must be in the
  Target Profile, like a CSF outcome.

Privacy Framework rows are not CSF outcomes, so the SP 1353 prompt rules for Function, Category or
Subcategory rows skip them, and the per-Function bars and outcome map in the report count CSF rows
only. Rules for every row, such as the Use Case 3 blank-cell check, still apply. In the report,
their findings are grouped as "Privacy Framework 1.0 outcomes".

csf-verify follows Privacy Framework 1.0, the version the Genomic Data profile (second public
draft) uses. The draft Privacy Framework 1.1 (NIST CSWP 40, initial public draft) is not bundled.

## Record of the review (2026-12-11)

Each profile's own file was downloaded on 2026-12-11 and every CSF identifier in it was compared
with csf-verify's Core, using
[`scripts/review_community_profiles.py`](https://github.com/henriquebianco-hub/csf-verify/blob/main/scripts/review_community_profiles.py).
To reproduce it, download the same files (the SHA256 shows whether NIST has since changed one) and
run the script. "Subcategories" counts the distinct CSF 2.0 Subcategory IDs the file uses; all 106
means the profile covers the whole Core.

| Profile | Version checked | File and SHA256 (first 12) | Subcategories | Identifiers not in the Core | Works with csf-verify |
| --- | --- | --- | --- | --- | --- |
| [Energy Sector Cloud Cybersecurity Profile](https://www.energy.gov/ceser/energy-sector-cloud-cybersecurity-profile) (DOE CESER) | December 2026 | [spreadsheet](https://www.energy.gov/documents/energy-sector-cloud-cybersecurity-profile-spreadsheet-december-2026), `e482aa280706` | 106 | 7 CSF 1.1 Category IDs (PR.AC, PR.IP, ...), only in its informative references to SP 800-82r3 | Yes. Outcome text compared row by row: 106 of 106 match |
| [O-RAN for federal agencies](https://csrc.nist.gov/pubs/ir/8623/ipd) (NIST IR 8623) | Initial public draft, Sep 2026 | [PDF](https://nvlpubs.nist.gov/nistpubs/ir/2026/NIST.IR.8623.ipd.pdf), `d5ead173d71c` | 96 | None | Yes |
| [Cyber AI Profile](https://csrc.nist.gov/pubs/ir/8596/iprd) (NIST IR 8596) | Initial preliminary draft, Dec 2025 | [PDF](https://nvlpubs.nist.gov/nistpubs/ir/2025/NIST.IR.8596.iprd.pdf), `4744b04dd75a` | 106 | None | Yes |
| [Transit](https://csrc.nist.gov/pubs/ir/8576/final) (NIST IR 8576) | Final, Aug 2026 | [PDF](https://nvlpubs.nist.gov/nistpubs/ir/2026/NIST.IR.8576.pdf), `8fe18ed14684` | 106 | None | Yes |
| [Manufacturing](https://csrc.nist.gov/pubs/ir/8183/r2/ipd) (NIST IR 8183 Rev. 2) | Initial public draft, Sep 2025 | [PDF](https://nvlpubs.nist.gov/nistpubs/ir/2025/NIST.IR.8183r2.ipd.pdf), `b55e4aa170a5` | 106 | None | Yes |
| [PNT](https://csrc.nist.gov/pubs/ir/8323/r2/ipd) (NIST IR 8323 Rev. 2) | Initial public draft, May 2026 | [PDF](https://nvlpubs.nist.gov/nistpubs/ir/2026/NIST.IR.8323r2.ipd.pdf), `55ab9afe6085` | 69 | 6 withdrawn IDs (ID.AM-06, PR.AC-01, PR.AC-04, PR.DS-05, PR.IP-09, PR.PT-04) and "RS.RA", in the appendix's quick-reference pages (pp. 120 to 123) | Yes for its profile tables. csf-verify flags the 7 outdated IDs, with where NIST moved the withdrawn ones. Rev. 1 (2023) is CSF 1.1-based |
| [Incident Response](https://csrc.nist.gov/pubs/sp/800/61/r3/final) (NIST SP 800-61 Rev. 3) | Final, Apr 2025 | [PDF](https://nvlpubs.nist.gov/nistpubs/SpecialPublications/NIST.SP.800-61r3.pdf), `e5593d6bb85d` | 106 | None | Yes |
| [Semiconductor Manufacturing](https://csrc.nist.gov/pubs/ir/8546/2pd) (NIST IR 8546) | Second public draft, Dec 2026 | [PDF](https://nvlpubs.nist.gov/nistpubs/ir/2026/NIST.IR.8546.2pd.pdf), `3bc77d21b1f3` | 106 | None | Yes |
| [Ransomware](https://csrc.nist.gov/pubs/ir/8374/r1/final) (NIST IR 8374 Rev. 1) | Final, Jun 2026 | [PDF](https://nvlpubs.nist.gov/nistpubs/ir/2026/NIST.IR.8374r1.pdf), `f32db66cfa00` | 43 | None | Yes |
| [Genomic Data](https://csrc.nist.gov/pubs/ir/8467/2pd) (NIST IR 8467) | Second public draft, Dec 2024 | [PDF](https://nvlpubs.nist.gov/nistpubs/ir/2024/NIST.IR.8467.2pd.pdf), `573191dee67b` | 106 | 100 Privacy Framework 1.0 IDs | Yes, since 1.3: its Privacy Framework rows are checked against the bundled Privacy Framework 1.0 Core. Before 1.3, each of them was reported as an error (not a CSF outcome identifier) |

Reviewed from the publisher's page only, without the profile file:

| Profile | Publisher | Status | Works with csf-verify |
| --- | --- | --- | --- |
| [CSA Cloud Community Profile (CCM v4)](https://cloudsecurityalliance.org/artifacts/nist-csf-v2-cloud-community-profile-based-on-ccm-v4) | Cloud Security Alliance | Released Oct 2024; CSF 2.0 | The CSF outcomes, by its description; the CCM addendum requirements are not checked |
| [CRI Profile v2.2](https://cyberriskinstitute.org/cri-profile-overview/) | Cyber Risk Institute | Aligned to CSF 2.0; free behind a registration form | No: built on CRI's 318 diagnostic statements |
| [CRI Cloud Profile v2.0](https://cyberriskinstitute.org/cloud-profile/) | Cyber Risk Institute | Aligned to CSF 2.0; free behind a registration form | No: built on CRI diagnostic statements |
| Internet Routing Security Profile | CableLabs | The specification page loaded no document | Not assessed |
| Telecom Profile v1.0 and v2.0 | Commercial | Paid; the shop pages did not load | Not assessed |

## What the review changed

**GV.OC-04 wording.** csf-verify's Core snapshot used to be built from NIST's Organizational
Profile Template v1.0. For GV.OC-04 the template reads "services that stakeholders depend on",
while the CSF 2.0 itself ([NIST CSWP 29](https://doi.org/10.6028/NIST.CSWP.29), Appendix A), NIST's
CSF 2.0 Reference Tool and the DOE profile read "services that **external** stakeholders depend
on". The Core is now built from the Reference Tool's official export, which has the CSWP 29
wording. Analyses that copy the template's wording still pass the outcome text check. The other
133 outcome texts are the same in both sources.

## Outcomes from other catalogs

Four profiles add outcomes that are not in the CSF Core, taken from another framework or written
by the profile's authors:

| Catalog | Used by | Outcome IDs | Availability |
| --- | --- | --- | --- |
| [NIST Privacy Framework 1.0](https://www.nist.gov/privacy-framework) | Genomic Data | Their own (for example `ID.IM-P1`) | Free, NIST. Bundled and checked since 1.3 |
| CSA Cloud Controls Matrix v4 | CSA Cloud | CCM control IDs, in an addendum column | Free download from CSA, under CSA's terms |
| CRI diagnostic statements | CRI Profile, CRI Cloud Profile | CRI's own, chosen by an impact tier | Free behind a registration form, under CRI's terms |

Checking those outcomes would mean bundling each catalog the way csf-verify bundles the CSF Core:
its IDs, its text and its version, with a pinned source. The trade-off:

- **What it adds:** users of those four profiles would get the same ID and text checks for every
  row, not only the CSF rows.
- **What it costs:** each catalog is another document to pin, update when it changes, and test.
  CCM and CRI come with their own terms of use, which must allow redistribution before any of their
  text goes into csf-verify; without that, csf-verify could check only the IDs a user supplies.
- **What happens today:** the Privacy Framework is bundled (since 1.3; see
  [above](#privacy-framework-outcomes)). Rows with IDs from CCM, CRI or any other catalog are
  reported by the Core ID check as not CSF outcome identifiers, so they are visible, not silently
  accepted. These are errors, so a profile with such rows fails the default `--fail-on error`;
  read them as expected findings.

The NIST Privacy Framework was the natural first candidate: it is free, it comes from NIST, and it
uses the same Function, Category and Subcategory structure as the CSF.

## Roadmap

csf-verify was built to check analyses made with the SP 1353 prompts. The review above shows it can
cover more of the community profiles, so they are on the roadmap:

| Version | Planned | Profiles it helps |
| --- | --- | --- |
| v1.0 | Core built from NIST's CSF 2.0 Reference Tool export; CSF 1.1 identifiers reported with where NIST moved them; this page and its dated record | The 9 profiles that use only the CSF Core work as they are |
| v1.2 | A check that a Target Profile covers every outcome a community profile selects, read from NIST's Community Profile template or a list of outcome IDs (with an optional priority) that the user supplies; [above](#checking-a-target-profile-against-its-community-profile) | All 16, for their CSF outcomes |
| v1.3 (done) | NIST Privacy Framework 1.0 outcomes, bundled and checked like the CSF Core; [above](#privacy-framework-outcomes) | Genomic Data (second public draft; rechecked when IR 8467 is final) |
| Later | CSA Cloud Controls Matrix v4 and CRI diagnostic statements, if their terms of use allow redistribution; otherwise ID checks against a list the user supplies | CSA Cloud, CRI Profile, CRI Cloud Profile |

The Telecom and Internet Routing profiles will be reviewed if a readable copy becomes available.
