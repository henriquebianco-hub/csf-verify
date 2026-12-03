# Changelog

All notable changes to csf-verify. The format follows Keep a Changelog; versions follow semantic
versioning. Profiles carry their own versions, recorded in every report.

## [Unreleased]

### Added (v0.1 scope)

- Python package and CLI: `check`, `demo`, `report`, `profiles list`, `rules explain`.
- CSF 2.0 Core snapshot (IDs and outcome text from columns A-B of NIST's Organizational Profile
  Template v1.0, with SHA256), until the CPRT export URL is confirmed.
- Profiles `csf-2.0` 0.1.0 (2 rules) and `sp1353-ipd.uc2` 0.1.0 (20 rules), following NIST's
  SP 1353 IPD Use Case 2 full prompt. Every quote is tested against the reference file.
- 17 generic check types; NIST specifics come from profile parameters.
- Loaders for XLSX and CSV analyses (including the source register, assumptions and verification
  parts), the organization's source register, sources (Markdown, TXT, DOCX, PDF), risk register and
  system of record. Every loader accepts bytes.
- Organization config `csf-verify.org.yaml` (assessment date, citation patterns, risk register
  columns, declared record checks).
- Reports: `findings.json` (with schema), `report.md`, and a self-contained interactive
  `report.html` meeting acceptance criteria R1-R13.
- Device security lifecycle example pack with 20 planted mistakes and golden reports.
- JSON Schemas for profiles, findings and the organization config; generated rule reference in
  `docs/rules/`.
