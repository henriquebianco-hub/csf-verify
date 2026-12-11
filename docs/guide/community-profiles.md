# CSF 2.0 Community Profiles

NIST lists 16 [CSF 2.0 Community Profiles](https://www.nist.gov/cyberframework/csf-20-profiles):
baselines of CSF outcomes that a sector or technology community agrees on, which an organization
can start its own Target Profile from. They are not separate versions of the CSF. The ones built
on CSF 2.0 pick and prioritize outcomes from the same Core, with the same 106 subcategory IDs and
the same outcome text, and add sector guidance next to each one.

So an analysis built from one of them is checked like any other: csf-verify's Core checks (valid
IDs, matching outcome text) apply unchanged. csf-verify does not yet check that a Target Profile
covers the outcomes a community profile selects; that is planned for v1.1 (see the roadmap below).

Reviewed on 2026-12-11.

## Which profiles work as they are

| Profile | Publisher | CSF version | Works with csf-verify |
| --- | --- | --- | --- |
| [Energy Sector Cloud Cybersecurity Profile](https://www.energy.gov/ceser/energy-sector-cloud-cybersecurity-profile) | DOE CESER | 2.0 | Yes. Its spreadsheet was compared row by row with the bundled Core: all 106 subcategory IDs match |
| [O-RAN for federal agencies (IR 8623, draft)](https://csrc.nist.gov/pubs/ir/8623/ipd) | NIST | 2.0 | Yes |
| [Cyber AI Profile (IR 8596, draft)](https://csrc.nist.gov/pubs/ir/8596/iprd) | NIST | 2.0 | Yes |
| [Transit (IR 8576)](https://csrc.nist.gov/pubs/ir/8576/final) | NIST | Listed under CSF 2.0 profiles | Yes, if it uses CSF 2.0 IDs as expected (not yet confirmed) |
| [Manufacturing (IR 8183 Rev. 2, draft)](https://csrc.nist.gov/pubs/ir/8183/r2/ipd) | NIST | 2.0 | Yes |
| [PNT (IR 8323)](https://csrc.nist.gov/pubs/ir/8323/r2/ipd) | NIST | Rev. 1: 1.1. Rev. 2 draft: 2.0 | Rev. 2: yes. Rev. 1 IDs are reported as not in the CSF 2.0 Core, which is correct |
| [Incident Response (SP 800-61 Rev. 3)](https://csrc.nist.gov/pubs/sp/800/61/r3/final) | NIST | 2.0 | Yes |
| [Semiconductor Manufacturing (IR 8546, draft)](https://csrc.nist.gov/pubs/ir/8546/2pd) | NIST | 2.0 | Yes |
| [Ransomware (IR 8374 Rev. 1)](https://csrc.nist.gov/pubs/ir/8374/r1/final) | NIST | 2.0 | Yes |
| [Genomic Data (IR 8467, draft)](https://csrc.nist.gov/pubs/ir/8467/2pd) | NIST | 2.0 and Privacy Framework 1.0 | The CSF outcomes, yes. The Privacy Framework outcomes are not checked |
| [CSA Cloud Community Profile (CCM v4)](https://cloudsecurityalliance.org/artifacts/nist-csf-v2-cloud-community-profile-based-on-ccm-v4) | Cloud Security Alliance | 2.0 | The CSF outcomes, yes. The CCM addendum requirements are not checked |
| [CRI Profile v2.2](https://cyberriskinstitute.org/cri-profile-overview/) | Cyber Risk Institute | Aligned to 2.0 | No: built on CRI's 318 diagnostic statements |
| [CRI Cloud Profile v2.0](https://cyberriskinstitute.org/cloud-profile/) | Cyber Risk Institute | Aligned to 2.0 | No: built on CRI diagnostic statements |
| Internet Routing Security Profile (CableLabs) | CableLabs | Not assessed | The document could not be read |
| Telecom Profile v1.0 and v2.0 | Commercial | Not assessed | Paid documents; not reviewed |

## What the review changed

**GV.OC-04 wording.** csf-verify's Core snapshot is built from NIST's Organizational Profile
Template v1.0. For GV.OC-04 the template reads "services that stakeholders depend on", while the
CSF 2.0 itself ([NIST CSWP 29](https://doi.org/10.6028/NIST.CSWP.29), Appendix A) and the DOE
profile read "services that **external** stakeholders depend on". The Core now uses the CSWP 29
wording and records the template's text beside it. Analyses that copy the template's wording still
pass the outcome text check. The other 105 subcategories match CSWP 29 apart from dash and
apostrophe styles, which the check ignores.

## Outcomes from other catalogs

Four profiles add outcomes that are not in the CSF Core, taken from another framework or written
by the profile's authors:

| Catalog | Used by | Outcome IDs | Availability |
| --- | --- | --- | --- |
| [NIST Privacy Framework 1.0](https://www.nist.gov/privacy-framework) | Genomic Data | Their own (for example `ID.IM-P1`) | Free, NIST |
| CSA Cloud Controls Matrix v4 | CSA Cloud | CCM control IDs, in an addendum column | Free download from CSA, under CSA's terms |
| CRI diagnostic statements | CRI Profile, CRI Cloud Profile | CRI's own, chosen by an impact tier | Free behind a registration form, under CRI's terms |

Checking those outcomes would mean bundling each catalog the way csf-verify bundles the CSF Core:
its IDs, its text and its version, with a pinned source. The trade-off:

- **What it adds:** users of those four profiles would get the same ID and text checks for every
  row, not only the CSF rows.
- **What it costs:** each catalog is another document to pin, update when it changes, and test.
  CCM and CRI come with their own terms of use, which must allow redistribution before any of their
  text goes into csf-verify; without that, csf-verify could check only the IDs a user supplies.
- **What happens today:** rows with IDs from those catalogs are reported by the Core ID check as
  not CSF outcome identifiers, so they are visible, not silently accepted.

The NIST Privacy Framework is the natural first candidate if this is taken on: it is free, it comes
from NIST, and it uses the same Function, Category and Subcategory structure as the CSF.

## Roadmap

csf-verify was built to check analyses made with the SP 1353 prompts. The review above shows it can
cover more of the community profiles, so they are on the roadmap:

| Version | Planned | Profiles it helps |
| --- | --- | --- |
| v1.0 | GV.OC-04 follows CSWP 29; this page | The 9 profiles that use only the CSF Core work as they are |
| v1.1 | A check that a Target Profile covers every outcome a community profile selects, from a list of outcome IDs (with an optional priority) that the user supplies | All 16, for their CSF outcomes |
| v1.2 | NIST Privacy Framework outcomes, bundled and checked like the CSF Core | Genomic Data (when IR 8467 is final) |
| Later | CSA Cloud Controls Matrix v4 and CRI diagnostic statements, if their terms of use allow redistribution; otherwise ID checks against a list the user supplies | CSA Cloud, CRI Profile, CRI Cloud Profile |

The Telecom and Internet Routing profiles will be reviewed if a readable copy becomes available.
