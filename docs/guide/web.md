# Use the browser page

If you'd rather not use the command line, csf-verify has a page where you pick your files, select
**Run the checks** and read the report. It runs exactly the same checks as `csf-verify check`
and gives the same findings.

**Your files are not uploaded anywhere.** The page runs csf-verify's Python code inside your
browser tab, using [Pyodide](https://pyodide.org) (Python for web browsers). The files you pick
are read by the tab and stay in its memory until you close it.

![The browser page as it opens: the version, the three steps, and the Check an analysis tab with the four use-case cards](../images/app-check.png)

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

1. **Pick the SP 1353 use case** your analysis follows: Governance Review (Use Case 1),
   Current State Profile (Use Case 2) or Target State Profile (Use Case 3). Each card says what
   kind of file the analysis is. Below the cards, choose the NIST prompt the AI was given (keep
   the full prompt if you are not sure). For a file that did not come from an SP 1353 prompt,
   such as a gap analysis, pick the fourth card, **CSF identifiers only**: it checks only the CSF
   identifiers in the file, and takes no other files
   ([more](identifiers-only.md)).
2. **Add your own files.** Drop the AI-generated analysis on the large box, or select
   **choose a file**. It is the only required file. Under **Optional: more files, more checks**,
   each row says which checks a file turns on; select **Add file** or drop the file on the row.
   The page shows only the rows that apply to the use case you chose, and lists the files you
   picked, each with a button to take it out again. The report lists any check that could not
   run and which file it needed. [Prepare your inputs](inputs.md) describes each one.
3. Select **Run the checks**. The line beside the button says what will be checked.

The page has two tabs. **Check an analysis** holds the form; when the checks finish, the page
switches to **Report**, where the report fills the window, with a one-line summary and buttons to
download the report as HTML or Markdown, the findings as JSON or SARIF, and for a workbook the
annotated copy. They are the same files the command line writes. Switch between the tabs at any
time. **Open in a new tab to print** opens the report in a browser tab of its own, which prints
(Ctrl+P, or Cmd+P on a Mac) like any page and stays open while you go on. **Check another
analysis** clears the files and the results and takes you back to the form. If a result looks
wrong, or the check stops with an error, **Download a bug report** under the status line gives a
summary to attach to an issue, with no text from your files (see
[Reporting a problem](reporting-a-problem.md)).

![The Report tab after checking the Use Case 2 example: the summary line, Open in a new tab to print, Check another analysis, the download buttons, and the report below them](../images/app-report.png)

**No files at hand?** In step 2, **Fill in example files** puts the fictional example's files for
the chosen use case in the boxes, so you can see what goes where. It is only a demo: **Run the
checks** then checks them like any other files.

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
