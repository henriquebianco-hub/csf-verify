# Third-party components

csf-verify is Apache-2.0. It uses the components below; none is copied into generated reports, and
only the files under "Copied into this repository" are copied into the repository itself, so each
other one's license travels with its own package. The browser page's bundle (below) carries the
licenses of what it contains. NIST material is listed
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

## Browser page

`csf-verify ui` builds the [browser page](docs/guide/web.md) when it starts. The page's bundle
(`csf-verify-bundle.zip`) contains copies of openpyxl, et_xmlfile, python-docx and pypdf taken
from your installation, and the page serves their license files at `licenses/`. The page loads
the rest from Pyodide's download site; nothing from Pyodide is copied into this repository.

| Component | License | Use | Project |
| --- | --- | --- | --- |
| Pyodide 314.0.8 | MPL-2.0 | Python in the browser (loaded from cdn.jsdelivr.net, or from a folder you give with `--pyodide-dir`) | https://github.com/pyodide/pyodide |
| Pyodide's builds of pydantic, pydantic-core, PyYAML, Jinja2, MarkupSafe, lxml, typing-extensions, annotated-types, typing-inspection | As listed above; lxml BSD-3-Clause; annotated-types and typing-inspection MIT; typing-extensions PSF-2.0 | The same libraries as the command line, compiled for the browser | https://pyodide.org |

## AI models (not distributed)

csf-verify ships no AI model and no provider SDK. If you use the optional AI-assisted checks, the
model you choose (for example one you download with Ollama, or a hosted service) is used under its
own license and terms, which you accept with its provider.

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
| RapidFuzz | MIT | https://github.com/rapidfuzz/RapidFuzz (tests compare csf-verify's own similarity scores with it) |
| pytest, pytest-cov, ruff, mypy, jsonschema | MIT / Apache-2.0 | Tests, lint, types, schema validation | PyPI |

## Copied into this repository

Contributor tooling for the [system map](map/AGENTS.md); not part of the package or any report.

| Component | License | Files | Project |
| --- | --- | --- | --- |
| icm-architect (commit 8bc2f56) | MIT, text in [map/_tools/LICENSE-icm-architect.txt](map/_tools/LICENSE-icm-architect.txt) | `map/_tools/index.py`, `map/_tools/links.py`, `map/_templates/object.md`, `map/_templates/process.md` (unmodified) | https://github.com/RinDig/icm-architect |

## Design references

- Severity colors use the Okabe-Ito color-blind-safe palette: Okabe, M. and Ito, K. (2008),
  "Color Universal Design (CUD): How to make figures and presentations that are friendly to
  colorblind people."

`report.html` contains only csf-verify's own code (template, CSS, script and SVG), so a report
needs no third-party notice.
