# Install csf-verify

csf-verify is a command-line tool written in Python, with a [browser page](web.md) for those who
prefer not to use the command line. Installation takes about five minutes.

**Just want the browser page?** Download the csf-verify folder and double-click
`csf-verify-ui.cmd` (Windows), or run `./csf-verify-ui.sh` (macOS, Linux). If Python is missing it
tells you where to get it, and it installs the rest by itself. See [Use the browser page](web.md).

## What you need

- **Python 3.11 or newer.** [Download Python](https://www.python.org/downloads/) if you don't
  have it. To check, open a terminal (Command Prompt or PowerShell on Windows, Terminal on macOS or
  Linux) and run `python3 --version` (on Windows, `py --version`).
- **uv**, a small tool that installs Python projects and their dependencies.
  [Install uv](https://docs.astral.sh/uv/getting-started/installation/). uv can also download
  Python for you if you don't have a suitable version.

## Install

From [PyPI](https://pypi.org/project/csf-verify/):

```bash
uv tool install csf-verify
```

(`pipx install csf-verify` or `pip install csf-verify` work too.) This gives you a `csf-verify`
command you can run from any folder, in its own environment; it does not change your system
Python.

## Check it works

```bash
csf-verify --version
csf-verify demo --out demo-report
```

The second command should end with "This is a demo on fictional data; the findings are expected."
Open `demo-report/report.html` in your browser.

## Or work from the source

To read the code, change it, or use the browser page launchers (`csf-verify-ui.cmd`,
`csf-verify-ui.sh`), clone the repository instead:

```bash
git clone https://github.com/henriquebianco-hub/csf-verify
cd csf-verify
uv sync
```

`uv sync` creates a private environment inside the `csf-verify` folder. There, put `uv run` in
front of every command, as in `uv run csf-verify demo --out demo-report`.

## Update

```bash
uv tool upgrade csf-verify
```

From the source: `git pull` and `uv sync` in the `csf-verify` folder.

## Uninstall

```bash
uv tool uninstall csf-verify
```

From the source: delete the `csf-verify` folder.
