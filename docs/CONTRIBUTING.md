# Contributing to csf-verify

Thank you for helping. csf-verify is used to review security analyses, so accuracy and
traceability matter more than speed. This page covers what you need to know; the
[technical design](technical-design.md) and [AGENTS.md](https://github.com/henriquebianco-hub/csf-verify/blob/main/AGENTS.md) have the full detail.

## Ground rules

- **Synthetic data only.** Examples, fixtures and bug reports use fictional organizations and
  public information. Never commit or attach real organizational documents, even redacted ones.
- **Rules come from their source, not from memory.** A rule in `profiles/sp1353-ipd/` must quote
  the NIST file it comes from, and a test checks that quote against the pinned copy in
  `reference/`. If NIST didn't write it, it doesn't go in the baseline.
- **Rules live in profiles, not code.** Check code in `src/csf_verify/checks/` is generic; NIST
  wording, column letters and status values go in YAML.
- **Never call it "compliance".** Findings describe what a cell says and which rule it breaks.
  The tool never says an organization is compliant or non-compliant.
- **Outputs are deterministic.** The same inputs must give byte-identical reports.

## Reporting a problem

- **Wrong or missing finding, or a check that stops with an error:** open an issue with the rule
  ID (or error code), a made-up sentence that reproduces it, what you expected, and the redacted
  `bug-report.json` from `--report-bug`. See [Reporting a problem](guide/reporting-a-problem.md).
- **Unclear documentation:** open an issue quoting the confusing part. Docs bugs are real bugs.
- **Security problem:** don't open an issue; follow [SECURITY.md](SECURITY.md).

## Making a change

You need Python 3.11+ and [uv](https://docs.astral.sh/uv/).

```bash
uv sync                                    # install with development tools
uv run pytest                              # all tests
uv run pytest tests/report -m browser      # HTML report tests (needs: uv run playwright install chromium)
uv run ruff check . && uv run ruff format --check .
uv run mypy src
```

Before opening a pull request:

1. Tests, ruff and mypy pass. If you touched the report, the browser tests pass too.
2. A new rule has a fixture that triggers it and one that passes.
3. If profiles changed, regenerate the rule reference with `uv run python scripts/gen_rule_docs.py`.
4. If outputs changed on purpose, regenerate the golden files with
   `uv run python scripts/update_golden.py` and say why in the commit message.
5. Add a line to [CHANGELOG.md](https://github.com/henriquebianco-hub/csf-verify/blob/main/CHANGELOG.md) under Unreleased.

Commits use the imperative mood ("Add UC1 section check") and hold one logical change each.

## Mutation testing (optional)

`mutmut` is not a project dependency. To check that the tests notice small code changes, install it
into the project environment and run a session:

```bash
uv pip install mutmut
.venv/bin/mutmut run --max-children 2
```

`[tool.mutmut]` in `pyproject.toml` copies `profiles/`, `schemas/`, `reference/` and `examples/`
into the mutation workspace. A full run is slow; focus it by adding `only_mutate` and
`pytest_add_cli_args_test_selection` to that table, for example on one check module and its tests.
The v1.0.2 work ran a focused session on `src/csf_verify/checks/word_limit.py`: 40 mutants, all
killed. Two initially survived because the tests checked the count but not the finding's column
and evidence; both are asserted now.

## License

By contributing, you agree that your contribution is licensed under the
[Apache License 2.0](https://github.com/henriquebianco-hub/csf-verify/blob/main/LICENSE), the project's license. Please follow the
[code of conduct](CODE_OF_CONDUCT.md).
