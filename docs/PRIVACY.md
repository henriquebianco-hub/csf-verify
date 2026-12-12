# Privacy

**Short version: csf-verify runs on your computer, reads only the files you give it, and sends
nothing anywhere.** There are no accounts, no telemetry, no analytics and no cookies. We can't see
your documents, your reports or even that you ran the tool.

This page explains what that means in practice, and what changes if you turn on the optional
features that do talk to other services. If anything here is unclear, please
[open an issue](https://github.com/henriquebianco-hub/csf-verify/issues).

## What csf-verify does with your files

When you run `csf-verify check`, or select **Run the checks** on the browser page, the tool:

- **reads** the analysis, source documents, registers and records you name on the command line;
- **never changes** those files. The annotated workbook is a new copy written next to the reports;
- **writes** its outputs (`report.html`, `report.md`, `findings.json`, `findings.sarif` and the
  annotated workbook) only to the output folder you choose;
- **makes no network connections.** The core checks contain no networking code at all, and they
  work with your network unplugged.

### The browser page

The [browser page](guide/web.md) (`csf-verify ui`) runs the same checks inside your browser tab:

- **Your files are not uploaded.** The page reads the files you pick into the tab's memory, runs
  the checks there, and creates the reports there. They are gone when you close the tab, unless
  you download them.
- **It is served from your own computer.** `csf-verify ui` starts a small web server that only
  your computer can reach (127.0.0.1). It serves the page and nothing else, and keeps no logs.
- **One download from the internet: Pyodide.** To run Python in the browser, the page downloads
  Pyodide 314.0.8 (Python compiled for web browsers, about 17 MB) from its official download site,
  cdn.jsdelivr.net. That request carries the usual web request details (such as your IP address,
  under jsDelivr's privacy policy) but nothing about you or your files. The page's Content
  Security Policy allows the code that handles your files to contact only that site and your own
  computer, and the automated tests check that every request it makes is a download (a GET).
- **Fully offline is possible.** With `csf-verify ui --pyodide-dir` pointing at a downloaded
  Pyodide release, the page makes no internet connections at all.

The HTML report is a single self-contained file. It loads no fonts, scripts or images from the
internet, and its Content Security Policy blocks it from contacting any server, so opening it does
not tell anyone that you did.

## What the outputs contain

Reports exist to help a reviewer, so they quote your material. Treat them as being as confidential
as the documents you checked:

- **Text from your analysis.** A finding shows the cell it is about, and that cell's text.
- **File names and fingerprints.** Each report lists the input file names (not their full paths)
  and a SHA-256 fingerprint of each file, so a reviewer can confirm which files were checked.
- **Tool and rule versions,** so the result can be reproduced.

### The bug report (`--report-bug`)

`bug-report.json`, written only when you ask for it with `--report-bug` or **Download a bug
report** on the browser page, is different: it is made to be shared, so it holds **no text from
your files**. It lists rule IDs, cells, outcome IDs, status words from NIST's prompts, and counts
such as `<text, 84 chars, 14 words>`, never file names, cell text, headings, finding messages or
error messages. Making it involves no network; it leaves your computer only if you attach it to
an issue yourself. See [Reporting a problem](guide/reporting-a-problem.md) for what it contains.

Reports do **not** contain your user name, computer name or folder paths. They contain no date or
time unless you set the `SOURCE_DATE_EPOCH` environment variable yourself. The annotated workbook
keeps the document properties (such as author) of the spreadsheet you gave it, as a copy should.

## Optional features that use other services

None of these are on by default, and the core checks never need them. The browser page is
listed because it downloads Pyodide when you open it.

| Feature | Status | What leaves your computer |
| --- | --- | --- |
| AI-assisted checks (`--ai`) | Available, off by default | For each citation checked: the claim, the citation and the cited passage (at most 2,500 characters), sent to the model **you** configure. With a local model (for example through Ollama), nothing leaves your computer. csf-verify prints which host receives them before it starts. Your API key is read from your environment and never written to a report, the cache or the terminal. See [AI-assisted checks](guide/ai.md). |
| Documentation website | Available | Opening the site on GitHub Pages sends GitHub the usual web request details (such as your IP address), under GitHub's privacy statement. The site loads no web fonts, analytics or trackers. |
| Browser page (`csf-verify ui`) | Available | Your files are not uploaded. The page downloads Pyodide from cdn.jsdelivr.net, sending the usual web request details but nothing about your files (see [The browser page](#the-browser-page)). |
| Browser page on the website | Available | The same page, hosted with the documentation site. Your files are still not uploaded; GitHub receives the usual web request details when you open the page. |

This table will be updated before any other feature like these ships.

## Installing and updating

Downloading csf-verify from GitHub (or from PyPI) is subject to those services'
privacy policies, like downloading any software. csf-verify itself does not check for updates or
contact anyone when it runs.

## Contact

Questions or concerns about privacy: open an issue on the
[GitHub repository](https://github.com/henriquebianco-hub/csf-verify/issues). For anything
sensitive, see [SECURITY.md](SECURITY.md) for how to reach the maintainer privately.

*Last updated: December 12, 2026 (csf-verify 1.0.2).*
