# Use the browser page

If you'd rather not use the command line, csf-verify has a page where you pick your files, select
**Run the checks** and read the report. It runs exactly the same checks as `csf-verify check`
and gives the same findings.

**Your files are not uploaded anywhere.** The page runs csf-verify's Python code inside your
browser tab, using [Pyodide](https://pyodide.org) (Python for web browsers). The files you pick
are read by the tab and stay in its memory until you close it.

## Open the page

**On the website, nothing to install:** [https://henriquebianco-hub.github.io/csf-verify/app/](https://henriquebianco-hub.github.io/csf-verify/app/). The page and Python run in your
browser tab; your files still stay on your computer.

**From your own copy of csf-verify:**

- **Windows:** double-click `csf-verify-ui.cmd` in the csf-verify folder.
- **macOS or Linux:** in a terminal, in the csf-verify folder, run `./csf-verify-ui.sh`.
- **Already installed?** Run `uv run csf-verify ui`.

The page opens in your web browser. Keep the terminal window open while you use it, and close it
(or press Ctrl+C) when you are done.

If Python isn't installed, the launcher says so and links to
[python.org/downloads](https://www.python.org/downloads/) and to
[uv](https://docs.astral.sh/uv/getting-started/installation/), which installs the right Python for
you. Install either one and run the launcher again. The first run then takes about a minute,
while the launcher installs csf-verify into a `.venv-ui` folder inside the csf-verify folder.

## Check your analysis

1. Choose the use case (Governance Review, Current State Profile or Target State Profile) and the
   NIST prompt the analysis was made with.
2. Choose the AI-generated analysis. This is the only required file.
3. Add your other files: source documents, organization config, source register, risk register
   and records. The page shows only the fields that apply to the use case you chose. Each file
   you add turns on more checks; the report lists any check that could not run and which file it
   needed. [Prepare your inputs](inputs.md) describes each one.
4. Select **Run the checks**.

The report appears below the form, with links to download it as HTML or Markdown, the findings as
JSON or SARIF, and for a workbook the annotated copy. They are the same files the command line
writes. If a result looks wrong, or the check stops with an error, **Download a bug report** under
the status line gives a summary to attach to an issue, with no text from your files (see
[Reporting a problem](reporting-a-problem.md)). To see what a result looks like first, select **Load the example files for this use case (a demo)**: it puts the fictional example's files in
the file boxes, so you can see what goes where, and **Run the checks** then checks them like
any other files.

## Good to know

- **Loading.** When the page opens, it downloads Pyodide (about 17 MB) from its official download
  site, cdn.jsdelivr.net. That request contains nothing about you or your files; your browser
  keeps a copy, so the next visit is faster. Then the page says "Ready".
- **No internet?** On a computer that has it, run `uv run python scripts/fetch_pyodide.py` in the
  csf-verify folder. It downloads the parts of Pyodide the page needs (about 20 MB) into a
  `pyodide` folder and checks each package's fingerprint. Copy that folder over and run
  `uv run csf-verify ui --pyodide-dir pyodide`. Nothing is then fetched from the internet at all.
- **Big files.** Everything happens in the tab, so a very large source document makes the run
  slower than on the command line. A typical analysis takes a second or two.
- **Different port.** The page is served at `http://127.0.0.1:8765/`, reachable only from your own
  computer. If that port is in use, the next free one is used; `--port` picks another.
- **Host it yourself.** `csf-verify ui --out my-folder` writes the page as plain files that any
  web server can host. It still runs entirely in each visitor's browser.
