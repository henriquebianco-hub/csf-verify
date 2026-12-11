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
- **Access to the repository.** Until v1.0 the repository is private, and you need to be invited.
  From v1.0, csf-verify will also be available from PyPI.

## Install

```bash
git clone https://github.com/henriquebianco-hub/csf-verify
cd csf-verify
uv sync
```

`uv sync` creates a private environment inside the `csf-verify` folder and installs everything
there. It does not change your system Python.

## Check it works

```bash
uv run csf-verify version
uv run csf-verify demo --out demo-report
```

The second command should end with "This is a demo on fictional data; the findings are expected."
Open `demo-report/report.html` in your browser.

## Running commands

Inside the `csf-verify` folder, put `uv run` in front of every command, as in the examples in this
guide. If you'd rather type `csf-verify` from anywhere, install it as a tool:

```bash
uv tool install .
```

## Update

```bash
cd csf-verify
git pull
uv sync
```

## Uninstall

Delete the `csf-verify` folder. If you ran `uv tool install .`, also run
`uv tool uninstall csf-verify`.
