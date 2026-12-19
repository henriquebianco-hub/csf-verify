# csf-verify

**Check AI-generated NIST CSF 2.0 analyses made with NIST SP 1353's use-case prompts before you rely on them.**

NIST's draft [SP 1353](https://csrc.nist.gov/pubs/sp/1353/ipd) shows how to use AI to build
Cybersecurity Framework 2.0 analyses, and says the results "should always be reviewed by qualified
personnel." csf-verify helps that reviewer. It runs checks derived from SP 1353's three use cases
and the CSF 2.0 Core, plus checks against your own records, and produces a report that shows every
problem, the check behind it and the NIST text that check is derived from. It reads the three
outputs SP 1353 describes (a governance report, and current and target profiles on NIST's
Organizational Profile template). For any other file, such as a gap analysis or an
implementation plan, it can [check only the CSF identifiers](guide/identifiers-only.md).

It runs on your computer, needs no AI or internet connection, and never uploads your documents.

<div class="grid cards" markdown>

- **New to csf-verify?** Start with the [user guide](guide/index.md): what it does, how to
  install it and how to run your first check.
- **Reviewing a report?** [Reading the report](guide/reading-the-report.md) explains every part.
- **Something went wrong?** See [troubleshooting](guide/troubleshooting.md) and the
  [FAQ](guide/faq.md). To report a wrong or missed finding without sharing your files, see
  [Reporting a problem](guide/reporting-a-problem.md).
- **Can I trust the findings?** [How csf-verify is validated](validation.md) shows the source and
  tests behind every rule.

</div>

csf-verify is an independent open-source project (Apache-2.0), not affiliated with or endorsed by
NIST. See [privacy](PRIVACY.md), [security](SECURITY.md) and [contributing](CONTRIBUTING.md).
