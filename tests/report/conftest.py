from __future__ import annotations

import os
from typing import Any

import pytest


@pytest.fixture(scope="session")
def browser_type_launch_args(browser_type_launch_args: dict[str, Any]) -> dict[str, Any]:
    """Use a preinstalled Chromium when CSFV_CHROMIUM points to one (no download needed)."""
    path = os.environ.get("CSFV_CHROMIUM")
    return {**browser_type_launch_args, **({"executable_path": path} if path else {})}
