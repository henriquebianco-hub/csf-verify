# Commands - install, test, lint, run, regenerate

Run from the repository root.

```bash
uv sync                                   # install with dev deps
uv run pytest                             # all tests
uv run pytest tests/checks/test_citation_required.py   # one file
uv run ruff check . && uv run ruff format --check .
uv run mypy src
uv run csf-verify demo                    # run on the example pack (UC2)
uv run csf-verify demo --use-case uc3     # run on the UC3 example (examples/device-lifecycle/uc3)
uv run csf-verify demo --use-case uc1     # run on the UC1 example (a Word report)
uv run csf-verify check examples/device-lifecycle/analysis-uc2.xlsx --use-case uc2 \
  --sources examples/device-lifecycle/sources --register examples/device-lifecycle/register.csv \
  --records examples/device-lifecycle/inventory.csv --out /tmp/report
uv run csf-verify report /tmp/report/findings.json --out /tmp/report   # re-render reports
uv run pytest tests/report tests/web -m browser   # browser tests (Playwright; the report tests
                                          # block the network, the web page tests fetch Pyodide)
uv pip install mutmut && .venv/bin/mutmut run --max-children 2  # optional mutation session (slow)
uv run csf-verify ui                      # open the browser page (served on 127.0.0.1)
uv run python scripts/fetch_pyodide.py    # download Pyodide for `csf-verify ui --pyodide-dir pyodide`
                                          # (CSFV_CHROMIUM=/path/to/chrome uses a local Chromium)
uv run python scripts/bump_version.py X.Y.Z   # release PR: version, changelog, citation, goldens, screenshots
uv run python scripts/update_golden.py    # rewrite every example's expected/ (deliberate changes only)
uv run python scripts/make_screenshots.py # retake docs/images/ and its stamp (CSFV_CHROMIUM=/path/to/chrome)
uv run python scripts/build_core.py       # rebuild the Core snapshot from reference/nist-csf-2.0/
uv run python scripts/make_device_lifecycle_uc3.py   # regenerate the UC3 example workbook
uv run python scripts/make_device_lifecycle_uc1.py   # regenerate the UC1 example report (--clean too)
uv run python scripts/gen_schemas.py      # regenerate schemas/ from the models
uv run python scripts/gen_rule_docs.py    # regenerate docs/rules/ from profiles
uv run python scripts/gen_validation.py   # regenerate docs/validation.md (rules, tests, examples)
uv run zensical serve                     # preview the docs site at http://localhost:8000
uv run zensical build --strict            # build it into site/ (CI does this)
uv run python scripts/make_device_lifecycle_analysis.py --clean   # regenerate the clean UC2 example
```

## Before declaring work done

Tests, ruff, and mypy pass, and if profiles changed, the rule docs and
`docs/validation.md` are regenerated and golden files updated deliberately (never just to make a
test pass; explain the change in the commit message). If the report or the web page changed, the
browser tests pass too.
