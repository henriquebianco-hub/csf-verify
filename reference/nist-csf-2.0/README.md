# NIST CSF 2.0 reference copy

`csf-2.0-cprt-export.json` is NIST's work, downloaded unmodified on 2026-12-11 from the JSON export
of the CSF 2.0 dataset (`CSF_2_0_0`) in NIST's Cybersecurity and Privacy Reference Tool, the data
behind the [CSF 2.0 Reference Tool](https://csrc.nist.gov/projects/cybersecurity-framework/filters):

https://csrc.nist.gov/extensions/nudp/services/json/nudp/framework/version/csf_2_0_0/export/json?element=all

SHA256 de36759d2f3f70a0f28ab9a95505259e568467923295a13d510a068939773e5a

It is not covered by this repository's Apache-2.0 license, and its inclusion does not imply NIST
endorsement of csf-verify.

It holds the CSF 2.0 Core (Functions, Categories and Subcategories with their outcome text), the
Implementation Examples, and the CSF 1.1 elements that CSF 2.0 withdrew, each with NIST's reason
("Incorporated into ..." or "Moved to ..."). `scripts/build_core.py` builds csf-verify's Core
snapshot (`src/csf_verify/core/data/csf-2.0.json`) from it. Checked on 2026-12-11: all 134 outcome
texts are identical to the earlier snapshot built from NIST's Organizational Profile Template v1.0,
apart from GV.OC-04, where the template drops "external". The export's sort keys list Detect's
Categories as DE.AE then DE.CM; CSWP 29 and the template list DE.CM first, and the snapshot keeps
that order.
