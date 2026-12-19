"""CITATION.cff names the released version, so a citation points to the code that was used."""

from __future__ import annotations

import tomllib

import yaml

from csf_verify import __version__
from tests.conftest import ROOT


def test_citation_version_matches_the_package() -> None:
    citation = yaml.safe_load((ROOT / "CITATION.cff").read_text(encoding="utf-8"))
    project = tomllib.loads((ROOT / "pyproject.toml").read_text(encoding="utf-8"))["project"]
    assert citation["version"] == __version__
    assert citation["license"] == project["license"]
    assert citation["cff-version"] == "1.2.0"
