# csf-verify user guide

csf-verify checks an AI-generated NIST Cybersecurity Framework (CSF) 2.0 analysis before anyone
relies on it. It is for the person NIST calls "qualified personnel": the security, risk or
compliance reviewer who has to sign off on what an AI tool wrote.

## Why it exists

NIST's draft [SP 1353](https://csrc.nist.gov/pubs/sp/1353/ipd) shows how to use AI to build CSF
2.0 analyses, with three use cases and ready-made prompts. It also says AI output "should always be
reviewed by qualified personnel." That review is slow and easy to get wrong by hand: an analysis
has over a hundred rows, each with several columns, citations and status words that must follow
the prompt exactly.

AI tools make predictable mistakes in this work:

- outdated CSF 1.1 identifiers or outcome text;
- rows that are missing, duplicated or out of order;
- claims with no citation, or citations to documents that don't exist;
- a planned or documented control described as if it were observed in practice;
- a status word the prompt does not allow ("Mostly in place");
- statements that contradict the organization's own records, such as "all devices run supported
  firmware" when the inventory shows otherwise.

csf-verify finds these mechanically, in seconds, and shows the reviewer exactly where each one is
and which rule it breaks, so their time goes on judgment rather than proofreading.

## What it checks

1. **What the SP 1353 prompt asks for** in the use case the analysis follows: checks derived from
   NIST's full prompts (or the shorter slide prompts, if that's what was used), each quoting the
   passage it comes from. SP 1353 is a draft guide with example prompts, not a standard.
2. **The official CSF 2.0 Core:** every identifier and outcome description.
3. **Your own sources and records:** that citations point to documents you supplied, and that
   claims agree with your inventory, requirements list or risk register.
4. **Optionally, with AI:** whether each cited passage really supports the claim, using a small
   local model or your own API key. Off by default and always labelled advisory; see
   [AI-assisted checks](ai.md).

Every rule quotes the NIST text it comes from. The [rule reference](../rules/index.md) lists them
all.

## What it doesn't do

- **It doesn't write analyses.** It only checks them.
- **It doesn't judge compliance.** A clean report means the analysis follows the prompt's rules
  and agrees with the records you gave it. It does not mean your organization is secure or
  compliant, and the reports never say so.
- **It doesn't replace the reviewer.** It catches mechanical problems so the reviewer can focus on
  whether the analysis is right.

## Use cases supported

| SP 1353 use case | What the AI produces | csf-verify |
| --- | --- | --- |
| Use Case 1: Governance Review | A written report (Word or Markdown) on the six GOVERN Categories | Supported |
| Use Case 2: Current State Profile | A spreadsheet on NIST's Organizational Profile template, describing current practice | Supported |
| Use Case 3: Target State Profile | The same template, describing targets | Supported |

## Your data stays with you

csf-verify runs on your computer and sends nothing anywhere: no accounts, no telemetry, no
uploads. The one exception is the optional AI-assisted checks with a hosted model you choose,
which send only each claim and the passage it cites. The browser page runs the checks inside your browser tab and does not upload your files
either. See the [privacy page](../PRIVACY.md).

## Where to go next

1. [Install csf-verify](install.md)
2. [Run the demo and your first check](quickstart.md), or [use the browser page](web.md)
3. [Prepare your inputs](inputs.md); if your Target Profile started from a sector baseline, see [CSF 2.0 Community Profiles](community-profiles.md)
4. [Read the report](reading-the-report.md)
5. [Troubleshooting](troubleshooting.md) and [FAQ](faq.md); found a problem? [Report it without sharing your files](reporting-a-problem.md)
6. [How csf-verify is validated](../validation.md)
