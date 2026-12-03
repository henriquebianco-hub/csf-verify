from __future__ import annotations

from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
EXAMPLE = ROOT / "examples" / "device-lifecycle"
NIST_TEMPLATE = (
    ROOT / "reference" / "nist-sp1353-ipd" / "CSF 2.0 Organizational Profile Template_v1.0.xlsx"
)
HALVERSTON = ROOT / "examples" / "nist-sp1353-halverston"


@pytest.fixture(autouse=True)
def _no_source_date_epoch(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.delenv("SOURCE_DATE_EPOCH", raising=False)
