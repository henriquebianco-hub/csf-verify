# Privacy

**Short version: csf-verify runs on your computer, reads only the files you give it, and sends
nothing anywhere.** There are no accounts, no telemetry, no analytics and no cookies. We can't see
your documents, your reports or even that you ran the tool.

This page explains what that means in practice, and what changes if you turn on the optional
features that do talk to other services. If anything here is unclear, please
[open an issue](https://github.com/henriquebianco-hub/csf-verify/issues).

## What csf-verify does with your files

When you run `csf-verify check`, the tool:

- **reads** the analysis, source documents, registers and records you name on the command line;
- **never changes** those files. The annotated workbook is a new copy written next to the reports;
- **writes** its outputs (`report.html`, `report.md`, `findings.json`, `findings.sarif` and the
  annotated workbook) only to the output folder you choose;
- **makes no network connections.** The core checks contain no networking code at all, and they
  work with your network unplugged.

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

Reports do **not** contain your user name, computer name or folder paths. They contain no date or
time unless you set the `SOURCE_DATE_EPOCH` environment variable yourself. The annotated workbook
keeps the document properties (such as author) of the spreadsheet you gave it, as a copy should.

## Optional features that use other services

None of these are on by default, and the core checks never need them.

| Feature | Status | What leaves your computer |
| --- | --- | --- |
| AI-assisted checks (`--ai`) | Planned | Only the claim being checked and the passage it cites, sent to the AI provider **you** configure. With a local model (for example through Ollama), nothing leaves your computer. Your API key is read from your environment and never written to a report or cache. |
| Documentation website | From v1.0 | Opening the site on GitHub Pages sends GitHub the usual web request details (such as your IP address), under GitHub's privacy statement. The site loads no web fonts, analytics or trackers. |
| Browser version | Planned | Your files are read inside your browser and are not uploaded. The website host receives the usual web request details (such as your IP address) when you open the page, under its own privacy policy. |

This table will be updated before any of these ships.

## Installing and updating

Downloading csf-verify from GitHub (and, from v1.0, from PyPI) is subject to those services'
privacy policies, like downloading any software. csf-verify itself does not check for updates or
contact anyone when it runs.

## Contact

Questions or concerns about privacy: open an issue on the
[GitHub repository](https://github.com/henriquebianco-hub/csf-verify/issues). For anything
sensitive, see [SECURITY.md](SECURITY.md) for how to reach the maintainer privately.

*Last updated: December 11, 2026 (csf-verify 0.2.0).*
