"""The release metadata must agree: the package, the changelog, the citation, the docs that name
the release, the screenshots and the sdist contents.

The version is written once, in ``src/csf_verify/__init__.py``; ``scripts/bump_version.py``
changes everything else that names a release. These tests make a release PR that missed one
fail, so the docs site and the browser page never show an older release than the package.
"""

from __future__ import annotations

import importlib.metadata as metadata
import importlib.util
import re
import tomllib
from pathlib import Path
from types import ModuleType

import pytest

from csf_verify import __version__

ROOT = Path(__file__).resolve().parents[2]
MAJOR, MINOR, PATCH = (int(x) for x in __version__.split("."))
MINOR_TAG = f"v{MAJOR}.{MINOR}"


def _pyproject() -> dict:
    return tomllib.loads((ROOT / "pyproject.toml").read_text("utf-8"))


def _text(rel: str) -> str:
    return (ROOT / rel).read_text("utf-8")


def _changelog_dates() -> dict[str, str]:
    return dict(
        re.findall(r"^## \[(\d+\.\d+\.\d+)\] - (\d{4}-\d{2}-\d{2})", _text("CHANGELOG.md"), re.M)
    )


def _section(text: str, heading: re.Pattern[str]) -> str:
    """The text under the first heading that matches, up to the next heading of its level."""
    match = heading.search(text)
    assert match, f"no heading matching {heading.pattern}"
    level = match.group(0).split(" ")[0]
    rest = text[match.end() :]
    end = re.search(rf"^#{{1,{len(level)}}} ", rest, re.M)
    return rest[: end.start()] if end else rest


def test_version_is_written_only_in_the_package() -> None:
    project = _pyproject()["project"]
    assert "version" not in project and "version" in project["dynamic"]
    assert _pyproject()["tool"]["hatch"]["version"]["path"] == "src/csf_verify/__init__.py"


def test_changelog_has_a_dated_section_for_this_version() -> None:
    log = _text("CHANGELOG.md")
    versions = re.findall(r"^## \[([^\]]+)\]", log, re.M)
    assert versions[0] == "Unreleased", "CHANGELOG.md starts with an [Unreleased] section"
    assert versions[1] == __version__, (
        f"the newest release in CHANGELOG.md is {versions[1]}, but the package is {__version__}; "
        "use scripts/bump_version.py"
    )
    assert __version__ in _changelog_dates(), f"## [{__version__}] in CHANGELOG.md has no date"


def test_citation_names_this_release() -> None:
    cff = _text("CITATION.cff")
    version = re.search(r"^version: (.+)$", cff, re.M)
    date = re.search(r"^date-released: (.+)$", cff, re.M)
    assert version and version.group(1).strip() == __version__
    assert date and date.group(1).strip() == _changelog_dates()[__version__]


def test_technical_design_marks_this_release_as_released() -> None:
    released = _changelog_dates()[f"{MAJOR}.{MINOR}.0"]
    rows = re.findall(
        r"^\| (v\d+\.\d+)( \(released (\d{4}-\d{2}-\d{2})\))? \|",
        _text("docs/technical-design.md"),
        re.M,
    )
    by_tag = {tag: date for tag, _, date in rows}
    assert by_tag.get(MINOR_TAG) == released, (
        f"docs/technical-design.md milestones: the {MINOR_TAG} row should read "
        f"'{MINOR_TAG} (released {released})'"
    )


def test_readme_roadmap_lists_this_release() -> None:
    roadmap = _section(_text("README.md"), re.compile(r"^## Roadmap$", re.M))
    assert re.search(rf"^\| {re.escape(MINOR_TAG)} \|", roadmap, re.M), (
        f"the README roadmap has no {MINOR_TAG} row"
    )


def test_release_checklist_ticks_this_release() -> None:
    checklist = _text("docs/release-checklist.md")
    heading = re.compile(rf"^### {re.escape(MINOR_TAG)}:.*$", re.M)
    if not heading.search(checklist):
        pytest.skip(f"docs/release-checklist.md plans nothing under {MINOR_TAG}")
    open_items = re.findall(r"^- \[ \] .*$", _section(checklist, heading), re.M)
    assert not open_items, f"{MINOR_TAG} is released but its checklist has open items: {open_items}"


def _stamp_module() -> ModuleType:
    spec = importlib.util.spec_from_file_location(
        "screenshot_stamp", ROOT / "scripts" / "screenshot_stamp.py"
    )
    assert spec and spec.loader
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def test_screenshots_show_this_version_and_page() -> None:
    stamp = _stamp_module()
    recorded = stamp.read()
    assert recorded["version"] == __version__ and recorded["sha256"] == stamp.digest(), (
        "docs/images/ was taken from another version, browser page or example report; "
        "retake it: uv run python scripts/make_screenshots.py (CSFV_CHROMIUM=/path/to/chrome)"
    )


def test_no_hard_coded_version_in_the_bug_form() -> None:
    form = _text(".github/ISSUE_TEMPLATE/bug-report.yml")
    assert not re.search(r'placeholder: "\d+\.\d+\.\d+"', form)


def test_sdist_includes_everything_the_docs_link_to() -> None:
    include = _pyproject()["tool"]["hatch"]["build"]["targets"]["sdist"]["include"]
    # CONTRIBUTING.md links to AGENTS.md, which links into map/; CLAUDE.md points to AGENTS.md.
    # All must be in the sdist for tests/test_docs_links.py.
    assert {"AGENTS.md", "CLAUDE.md", "map"} <= set(include)
    assert "tests" in include
    assert "reference" in include


def test_installed_metadata_matches() -> None:
    try:
        installed = metadata.version("csf-verify")
    except metadata.PackageNotFoundError:  # a bare source checkout
        pytest.skip("csf-verify is not installed in this environment")
    assert installed == __version__
