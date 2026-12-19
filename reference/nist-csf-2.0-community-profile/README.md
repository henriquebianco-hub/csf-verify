# NIST CSF 2.0 Community Profile template (draft) reference copy

`CSF_2-0_community_profile_template_draft.xlsx` is NIST's work, downloaded unmodified on
2026-12-18 from the "Draft CSF 2.0 Community Profile template" link on NIST's
[CSF 2.0 Profiles](https://www.nist.gov/cyberframework/csf-20-profiles) page:

https://www.nccoe.nist.gov/sites/default/files/2024-06/CSF_2-0_community_profile_template_draft.xlsx

SHA256 b1b5aa3ce2360296749db64645cbcc85cdc65350fab6600ea3703d58e41ad4e1

It is not covered by this repository's Apache-2.0 license, and its inclusion does not imply NIST
endorsement of csf-verify.

The template is "an optional supplemental resource to NIST CSWP #32, NIST Cybersecurity Framework
2.0: A Guide to Creating Community Profiles" (its About sheet). It has four sheets:

- **About**: what the template is for.
- **Profile Metadata**: Name, Description and Value columns; the first row is "Community Profile
  Name".
- **Community Profile**: one row per CSF 2.0 outcome (all 134), with the columns "CSF 2.0 Core",
  "CSF 2.0 Outcomes", "Priority (recommended)", "Rationale (recommended)", "Informative
  References/Mappings (recommended)", "Recommendations and Considerations (optional)",
  "Implementation Examples (optional)" and "Notes (optional)".
- **Column Descriptions**: what each column means. For Priority: "Any possible value can be
  specified, such as Yes/No, Low/Moderate/High, 1/2/3/4/5, or rankings (1, 2, 3…)."

The `community-coverage` rule of the Use Case 3 profiles reads a filled-in copy of this template
(sheet, header names and the values that mean "not selected" are the rule's params), and
`tests/test_community_profile.py` checks those params and the rule's quotes against this file.
The example community profile in `examples/device-lifecycle/uc3/` is made from it by
`scripts/make_device_lifecycle_uc3.py`.
