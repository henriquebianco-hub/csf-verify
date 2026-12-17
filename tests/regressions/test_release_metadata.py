"""The release metadata must agree: pyproject, package, sdist contents."""

from __future__ import annotations

import importlib.metadata as metadata
import tomllib
from pathlib import Path

import pytest

from csf_verify import __version__

ROOT = Path(__file__).resolve().parents[2]


def _pyproject() -> dict:
    return tomllib.loads((ROOT / "pyproject.toml").read_text("utf-8"))


def test_version_matches_the_package() -> None:
    assert _pyproject()["project"]["version"] == __version__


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
