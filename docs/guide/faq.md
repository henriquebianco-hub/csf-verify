# Frequently asked questions

**Is csf-verify an official NIST tool?**
No. It is an independent open-source project, not affiliated with or endorsed by NIST. It follows
NIST's published SP 1353 prompts and quotes them in every rule.

**Does it send my documents anywhere?**
No. It runs on your computer, makes no network connections and has no telemetry. See the
[privacy page](../PRIVACY.md).

**Which AI tool must I use?**
Any. csf-verify checks the output, not the tool that made it, as long as the analysis follows an
SP 1353 prompt and NIST's Organizational Profile template.

**Does a clean report mean we're compliant?**
No. It means the analysis follows its prompt's rules and agrees with the files you gave it. The
substance still needs a qualified reviewer, and csf-verify never makes compliance statements.

**Does it need AI or an internet connection?**
No. Every check is deterministic and works offline. Optional AI-assisted checks (`--ai`) are off
by default and can use a local model; see [AI-assisted checks](ai.md).

**Will the same files always give the same report?**
Yes. Same inputs and csf-verify version give byte-identical reports, so a report can be
reproduced and verified later.

**Why is a finding a "warning" and not an "error"?**
Each rule's severity is set in its profile. Errors are rules the prompt states outright or
contradictions with your records; warnings are things like word limits and wording that deserve a
look but may be acceptable. The [rule reference](../rules/index.md) shows each rule's severity.

**Can I add my organization's own rules?**
The engine supports extension profiles, whose findings are always labeled "Extension, not NIST
guidance". There's no guide for writing one yet; see the
[technical design](../technical-design.md#profiles-and-check-types).

**What happens when NIST finalizes SP 1353?**
A new profile for the final version will be added and become the default. The draft profile stays,
so analyses made under the draft can still be checked against the rules they followed.

**Is there a version without the command line?**
Yes. The [browser page](web.md) runs the same checks inside your browser, with no upload. Open it
on the project website (https://henriquebianco-hub.github.io/csf-verify/app/), with nothing to install, or from your own csf-verify folder (a
double-click on Windows).

**Where can I see that the checks work?**
[How csf-verify is validated](../validation.md) lists every rule with its NIST quote, where it
fires in the examples and the tests that cover it, plus the tests behind each report requirement
and privacy promise. The examples list their planted mistakes
([Use Case 1](https://github.com/henriquebianco-hub/csf-verify/blob/main/examples/device-lifecycle/uc1/README.md),
[Use Case 2](https://github.com/henriquebianco-hub/csf-verify/blob/main/examples/device-lifecycle/README.md),
[Use Case 3](https://github.com/henriquebianco-hub/csf-verify/blob/main/examples/device-lifecycle/uc3/README.md)), and the
[clean examples](https://github.com/henriquebianco-hub/csf-verify/blob/main/examples/device-lifecycle/clean/README.md) show a report with zero
findings.

**Does it check analyses written in another language?**
Partly. NIST publishes official translations of CSF 2.0 in 12 languages
([translations](https://www.nist.gov/cyberframework/translations)), but csf-verify compares outcome
text with the English Core and expects the English SP 1353 prompts. Checks on IDs, rows, allowed
values and your records work whatever the language; the outcome text check reports translated
outcome text as different from the Core. Translated Core text is a candidate for a later version,
subject to NIST's permission to redistribute the translations.

**Does it work with CSF 2.0 Community Profiles?**
Yes for most of them. See [CSF 2.0 Community Profiles](community-profiles.md).

**What if the SP 1353 prompt and NIST's Organizational Profile template disagree?**
csf-verify follows the prompt, because the prompt is what the AI was asked to do. Two places
where they differ:

- *Excluded outcomes.* The template's Column Descriptions say that when "Included in Profile?" is
  no, all other fields are left blank except Notes, and that a blank value counts as no. The Use
  Case 3 prompt asks for columns C, D, L, M, N, O, P and Q on all 134 rows, and the Use Case 2
  prompt says no cell in G or H may be blank. An analysis that blanks excluded rows the template's
  way gets "blank cell" findings. Review them as expected for those rows.
- *Column Q.* The template calls it "Target Selected Informative References". The Use Case 3
  prompt puts all source citations there (requirements, handbook, risk register). The template's
  own description of the column includes "requirements, organizational policies", so this fits,
  but if you also list NIST informative references (for example SP 800-53 controls), put them in
  Notes: in Q they are read as citations and must match your declared citation keys.
