"""Set a new release version everywhere it is written, in one step.

    uv run python scripts/bump_version.py 1.3.0            # dated today
    uv run python scripts/bump_version.py 1.3.0 --date 2026-12-20
    uv run python scripts/bump_version.py 1.3.0 --no-screenshots   # retake them later

The version is written in one place, ``src/csf_verify/__init__.py``: ``pyproject.toml`` reads it
from there (``[tool.hatch.version]``), the browser page, reports and bug reports take it from the
package, and the docs site is rebuilt from the release tag. This script changes the rest, which
name the release on purpose:

- ``src/csf_verify/__init__.py``: the version.
- ``CHANGELOG.md``: the ``[Unreleased]`` notes become ``[X.Y.Z] - date``, under a new empty
  ``[Unreleased]``.
- ``CITATION.cff``: ``version`` and ``date-released``.
- ``docs/technical-design.md``: the ``vX.Y`` milestone row is marked released (a new minor or
  major version only).
- every example's ``expected/`` reports, which name the version (``scripts/update_golden.py``).
- the README and guide screenshots, which show the version (``scripts/make_screenshots.py``,
  needs Playwright's Chromium or ``CSFV_CHROMIUM``).

``tests/regressions/test_release_metadata.py`` checks all of these, and that the README roadmap
and ``docs/release-checklist.md`` cover the release, so a release PR that misses one fails CI.
"""

from __future__ import annotations

import argparse
import datetime as dt
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
INIT = ROOT / "src" / "csf_verify" / "__init__.py"
CHANGELOG = ROOT / "CHANGELOG.md"
CITATION = ROOT / "CITATION.cff"
DESIGN = ROOT / "docs" / "technical-design.md"
VERSION = re.compile(r"^(\d+)\.(\d+)\.(\d+)$")


def _sub_once(pattern: str, repl: str, text: str, where: str) -> str:
    new, n = re.subn(pattern, repl, text, count=1, flags=re.MULTILINE)
    if n != 1:
        sys.exit(f"bump_version: could not find {pattern!r} in {where}")
    return new


def current() -> str:
    match = re.search(r'^__version__ = "([^"]+)"', INIT.read_text("utf-8"), re.MULTILINE)
    if not match:
        sys.exit("bump_version: no __version__ in src/csf_verify/__init__.py")
    return match.group(1)


def _key(version: str) -> tuple[int, ...]:
    match = VERSION.match(version)
    assert match
    return tuple(int(x) for x in match.groups())


def bump_text_files(new: str, date: str) -> None:
    old = current()
    if not VERSION.match(new):
        sys.exit(f"bump_version: {new!r} is not X.Y.Z")
    if _key(new) <= _key(old):
        sys.exit(f"bump_version: {new} is not newer than {old}")

    INIT.write_text(
        _sub_once(
            r'^__version__ = "[^"]+"',
            f'__version__ = "{new}"',
            INIT.read_text("utf-8"),
            "__init__.py",
        ),
        encoding="utf-8",
    )

    log = CHANGELOG.read_text("utf-8")
    unreleased = re.search(r"^## \[Unreleased\]\n(.*?)(?=^## \[)", log, re.MULTILINE | re.DOTALL)
    if not unreleased or not unreleased.group(1).strip():
        sys.exit("bump_version: CHANGELOG.md has no notes under [Unreleased]; write them first")
    log = _sub_once(
        r"^## \[Unreleased\]\n", f"## [Unreleased]\n\n## [{new}] - {date}\n", log, "CHANGELOG.md"
    )
    CHANGELOG.write_text(log, encoding="utf-8")

    cff = CITATION.read_text("utf-8")
    cff = _sub_once(r"^version: .*$", f"version: {new}", cff, "CITATION.cff")
    cff = _sub_once(r"^date-released: .*$", f"date-released: {date}", cff, "CITATION.cff")
    CITATION.write_text(cff, encoding="utf-8")

    major, minor, patch = _key(new)
    if patch == 0:
        design = DESIGN.read_text("utf-8")
        row = rf"^\| v{major}\.{minor} \|"
        if re.search(row, design, re.MULTILINE):
            design = _sub_once(
                row, f"| v{major}.{minor} (released {date}) |", design, "technical-design.md"
            )
            DESIGN.write_text(design, encoding="utf-8")
        else:
            print(f"note: docs/technical-design.md has no 'v{major}.{minor}' milestone row to mark")

    print(f"version {old} -> {new} ({date})")


def run(script: str) -> bool:
    print(f"running scripts/{script}")
    return (
        subprocess.run([sys.executable, str(ROOT / "scripts" / script)], cwd=ROOT).returncode == 0
    )


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("version", help="the new version, X.Y.Z")
    parser.add_argument(
        "--date", default=dt.date.today().isoformat(), help="release date, YYYY-MM-DD"
    )
    parser.add_argument(
        "--no-screenshots", action="store_true", help="leave the screenshots for later"
    )
    args = parser.parse_args()
    if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", args.date):
        sys.exit("bump_version: --date is YYYY-MM-DD")

    bump_text_files(args.version, args.date)
    if not run("update_golden.py"):
        sys.exit("bump_version: update_golden.py failed")
    shots = not args.no_screenshots and run("make_screenshots.py")
    print()
    print("Still by hand, in the same PR (the release-metadata tests check them):")
    print("- README.md roadmap and docs/release-checklist.md: this release's row and ticks")
    if not shots:
        print("- screenshots: uv run python scripts/make_screenshots.py (CSFV_CHROMIUM=<chrome>)")
    print("Then run the tests and open the release PR.")


if __name__ == "__main__":
    main()
