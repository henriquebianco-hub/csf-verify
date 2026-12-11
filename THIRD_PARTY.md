# Third-party components

csf-verify is Apache-2.0. It uses the components below; none is copied into this repository or
into generated reports, so each one's license travels with its own package. NIST material is listed
separately in [NOTICE](NOTICE).

## Runtime dependencies

Installed from PyPI as normal dependencies (see `pyproject.toml`; exact versions in `uv.lock`).

| Component | License | Use | Project |
| --- | --- | --- | --- |
| Jinja2 | BSD-3-Clause | HTML report template (autoescape) | https://github.com/pallets/jinja |
| MarkupSafe | BSD-3-Clause | HTML escaping, SVG labels | https://github.com/pallets/markupsafe |
| pydantic | MIT | Models, profile and config validation | https://github.com/pydantic/pydantic |
| Typer | MIT | Command line | https://github.com/fastapi/typer |
| openpyxl | MIT | Reading XLSX | https://foss.heptapod.net/openpyxl/openpyxl |
| PyYAML | MIT | Profiles and config | https://github.com/yaml/pyyaml |
| python-docx | MIT | DOCX source text | https://github.com/python-openxml/python-docx |
| pypdf | BSD-3-Clause | PDF source text | https://github.com/py-pdf/pypdf |
| RapidFuzz | MIT | Fuzzy text comparison | https://github.com/rapidfuzz/RapidFuzz |

## Development and test tools (not distributed)

| Component | License | Project |
| --- | --- | --- |
| Playwright for Python | Apache-2.0 | https://github.com/microsoft/playwright-python |
| pytest-playwright | Apache-2.0 | https://github.com/microsoft/playwright-pytest |
| axe-core | MPL-2.0 | https://github.com/dequelabs/axe-core |
| Zensical (docs site generator, with zensical-ui) | MIT (checked in the 0.1.6 wheel, Dec 11, 2026) | https://github.com/zensical/zensical |
| Python-Markdown | BSD-3-Clause | https://github.com/Python-Markdown/markdown |
| PyMdown Extensions | MIT | https://github.com/facelessuser/pymdown-extensions |
| axe-playwright-python | MIT (license file checked in the 0.1.10 wheel, Dec 3, 2026); bundles axe-core 4.14.1 (MPL-2.0) | https://github.com/pamelafox/axe-playwright-python |
| pytest, pytest-cov, ruff, mypy, jsonschema | MIT / Apache-2.0 | Tests, lint, types, schema validation | PyPI |

## Design references

- Severity colors use the Okabe-Ito color-blind-safe palette: Okabe, M. and Ito, K. (2008),
  "Color Universal Design (CUD): How to make figures and presentations that are friendly to
  colorblind people."

`report.html` contains only csf-verify's own code (template, CSS, script and SVG), so a report
needs no third-party notice.
