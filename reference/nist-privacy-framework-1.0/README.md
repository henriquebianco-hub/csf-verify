# NIST Privacy Framework 1.0 reference copy

`pf-1.0-cprt-export.json` is NIST's work, downloaded unmodified on 2026-12-19 from the JSON export
of the Privacy Framework 1.0 dataset (`PF_1_0_0`) in NIST's
[Cybersecurity and Privacy Reference Tool](https://csrc.nist.gov/projects/cprt) (CPRT), the same
service as the CSF 2.0 export in `reference/nist-csf-2.0/`:

https://csrc.nist.gov/extensions/nudp/services/json/nudp/framework/version/pf_1_0_0/export/json?element=all

SHA256 c20d7fade235a6e2a23abdfab48e091b150ccf82804e89dbb4d1812e0bc96f20

It is not covered by this repository's Apache-2.0 license, and its inclusion does not imply NIST
endorsement of csf-verify.

It holds the Privacy Framework 1.0 Core (5 Functions, 18 Categories and 100 Subcategories with their
outcome text, such as `ID.IM-P1` "Systems/products/services that process data are inventoried."),
NIST's sort order, and how each element relates to the Cybersecurity Framework (identical, adapted
or none). `scripts/build_privacy_framework.py` builds csf-verify's snapshot
(`src/csf_verify/core/data/privacy-framework-1.0.json`) from it.

csf-verify uses it for CSF 2.0 Community Profiles that select Privacy Framework outcomes beside CSF
outcomes, such as NIST's Genomic Data Profile (NIST IR 8467, second public draft), which selects all
100 Privacy Framework 1.0 Subcategories. The `privacy-framework-1.0` profile checks those IDs and
their text against this Core, as `csf-2.0` does for CSF outcomes.

A draft of Privacy Framework 1.1 (NIST CSWP 40, initial public draft, April 14, 2025) is not
final. csf-verify follows version 1.0, the one the Genomic Data profile uses.
