# Security policy

csf-verify reads documents that may describe an organization's security weaknesses, so we take
reports of security problems seriously.

## Supported versions

Only the latest release receives security fixes. Before v1.0, that means the newest 0.x version.

## Reporting a vulnerability

Please **do not** open a public issue for a security problem. Instead:

- use GitHub's **Report a vulnerability** button on the repository's Security tab (private
  vulnerability reporting, available once the repository is public), or
- if that is not available to you, contact the maintainer through their
  [GitHub profile](https://github.com/henriquebianco-hub) and ask for a private channel.

Please include what you found, how to reproduce it (a small synthetic file is ideal; never send
real organizational documents), and what an attacker could do with it.

What to expect:

- an acknowledgement within 5 working days;
- an assessment and, where needed, a fix plan within 30 days;
- credit in the release notes if you'd like it.

## What counts as a security problem

Examples that are in scope:

- a crafted spreadsheet, document or profile that makes csf-verify run code, read files it was not
  given, or write outside the output folder;
- a crafted input that makes the HTML report run script, contact a server, or escape its Content
  Security Policy;
- text from an input that ends up as a live formula in the annotated workbook;
- secrets (such as an AI provider key) written to any output.

Wrong or missing findings are bugs, not vulnerabilities: please report them as ordinary issues.
