# SP 1353 prompt rules - what each use case's full prompt asks (confirmed Dec 2, 2026)

A short reference; the profiles under `profiles/` are authoritative.

- **UC1:** six GV categories exactly (GV.OC, GV.RM, GV.RR, GV.PO, GV.OV, GV.SC), in that order.
  Status Aligned / Partial / Misaligned / Not addressed, judged on *internal consistency across the
  artifacts*, not alignment to CSF. Every evidentiary claim cites document + locator. Six required
  sections plus a status matrix with legend. No maturity scoring, tiering, benchmarking or
  remediation advice. The answer is a .docx: csf-verify reads it (or Markdown) by headings, one
  subsection per Category ID with a `Status:` line; rows use columns S (status) and E (evidence).
- **UC2:** part 1 source register with POL-xx / RR-xx / INT-xx IDs; all 106 Subcategories in
  template order; G and H never blank, each <= 40 words; H prefix Strength / Partial / Gap /
  Undetermined; "(documented process; not observed)" marker; "Not applicable - [reason]" for
  out-of-scope; "An uncited assertion is a fabrication."; the risk register evidences practice only
  where it describes implemented treatment, and "An open risk item corroborates a gap, not a
  control."; Assumptions table lists every Undetermined and not-observed row; part 4 self-check
  (106 rows, G/H filled, citations resolve, no duplicates).
- **UC3:** all 134 rows; populate C, D, L, M, N, O, P, Q only; N states Addressed / Partially
  addressed / Not addressed, extensions prefixed "Best practice applied:" with the standard named;
  N imperative, <= 55 words, no citations; O <= 40 words; P role titles only; all citations in Q,
  ordered requirements, Handbook, register; L Mandatory / High / Medium / Low with a Mandatory
  floor; M (1-4) only on Function and Category rows; Assumptions sheet with sections (a)-(e).
- **Abbreviated vs full differences:** UC2 prefixes (no Undetermined in abbreviated), UC3 citation
  placement (inline in N in abbreviated), UC3 notes ((a)-(c) in abbreviated).
