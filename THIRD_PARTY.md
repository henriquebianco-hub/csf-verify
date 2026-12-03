# Third-party components

csf-verify is Apache-2.0. It uses the components below; none is copied into this repository or
into generated reports, so each one's license travels with its own package. NIST material is listed
separately in [NOTICE](NOTICE).

## Runtime dependencies used by the HTML report

| Component | License | Project |
| --- | --- | --- |
| Jinja2 | BSD-3-Clause | https://github.com/pallets/jinja |
| MarkupSafe | BSD-3-Clause | https://github.com/pallets/markupsafe |

## Development and test tools (not distributed)

| Component | License | Project |
| --- | --- | --- |
| Playwright for Python | Apache-2.0 | https://github.com/microsoft/playwright-python |
| pytest-playwright | Apache-2.0 | https://github.com/microsoft/playwright-pytest |
| axe-core | MPL-2.0 | https://github.com/dequelabs/axe-core |
| axe-playwright-python | See its license file | https://github.com/pamelafox/axe-playwright-python |

## Design references

- Severity colors use the Okabe-Ito color-blind-safe palette: Okabe, M. and Ito, K. (2008),
  "Color Universal Design (CUD): How to make figures and presentations that are friendly to
  colorblind people."

The full list of runtime dependencies is in `pyproject.toml` once the package exists.
