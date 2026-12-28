# Real model output: NIST SP 1353 Use Case 2

Three workbooks written by Claude Opus 5.5, Claude Sonnet 5.5 and Claude Haiku 5.5 on
2026-12-16, each answering NIST's Use Case 2 full prompt (`reference/nist-sp1353-ipd/Use Case 2 -
Full Prompt.txt`, unmodified) with NIST's fictional Halverston Community Bank files
(`examples/nist-sp1353-halverston/`) as the attachments. Each model filled a copy of NIST's
Organizational Profile Template in place and added the "Source register", "Assumptions &
evidence gaps" and "Verification" sheets. The files are as the models wrote them.

They are AI-generated text about a fictional bank, built only from NIST's public example
material. The Halverston content they quote or summarize is NIST's
(https://csrc.nist.gov/pubs/sp/1353/ipd).

| File | SHA256 |
| --- | --- |
| claude-opus-uc2.xlsx | `ab9f6e22a390fb2c403459e0cf90fdc01c3927ab17ead7994053e4902c16c1d3` |
| claude-sonnet-uc2.xlsx | `d5417d0fb786a2991bc361d74b032bb63bc660e1616b913118c5479fe8366f7c` |
| claude-haiku-uc2.xlsx | `8acd78c9ef88d87c60700590ef267907e55cf814f750f12a5f6c4e1b2a468840` |

Claude judged every finding csf-verify 1.0.2 raised on them, and the maintainer confirmed each
verdict (`hand-check.csv`: one row per finding or group of findings, with the verdict and why,
plus the points the hand check found that csf-verify did not flag); the ones that were false alarms
were fixed in PR #47 (see `tests/regressions/test_real_model_output.py`).
`tests/regressions/test_real_model_workbooks.py` runs the whole check on each workbook and
plants a mistake of each kind the prompt forbids into the real text.
