# How to add things - rules, check types, AI providers, NIST versions

Read the rules in [rules.md](rules.md) first.

**A new rule that fits an existing check type:** edit the profile YAML only. Add `id`
(`<profile>.<usecase>.<slug>`), `check`, `params`, `severity`, `source`. Add an input that triggers it and one that passes: the example
pack under `examples/device-lifecycle/` (`tests/test_golden.py` expects every rule to fire on the
examples), or a small case built with `tests/helpers.py`. Regenerate rule docs. (`tests/fixtures/`
holds only real model output, kept for regression tests.)

**A new check type:** add `src/csf_verify/checks/<name>.py` with a pure function
`(context: CheckContext, params: dict) -> list[Finding]`, register it, document its params in the
profile schema, add passing and failing tests. Keep it generic; NIST specifics go in params.

**A new AI provider:** add an adapter in `ai/adapters/` implementing `Judge`. No changes outside
`ai/`.

**A new NIST version (e.g. SP 1353 final):** add a new profile directory (`sp1353-final/`) rather
than editing `sp1353-ipd/`. Switch the default in config. Keep the IPD profile for analyses made
under the draft.
