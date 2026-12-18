# Objects - the nouns of csf-verify, in five clusters

Open the cluster's `_index.md`, then one card. Clusters follow how someone editing asks, not the
folder layout.

| Cluster | What is in it |
|---|---|
| [rules/](rules/_index.md) | what decides a finding: profiles, rules, check types, organization config, the CSF Core |
| [inputs/](inputs/_index.md) | what a run reads: the analysis, its citations, sources, registers, records |
| [outputs/](outputs/_index.md) | what a run writes: findings, the findings report, HTML and other reports, the annotated workbook |
| [ai/](ai/_index.md) | the optional AI layer: the judge and its evaluation cases |
| [examples/](examples/_index.md) | the example pack, its golden files, and NIST's Halverston files |

Regenerate an index after changing cards: `python -I map/_tools/index.py map/objects/<cluster>`.
