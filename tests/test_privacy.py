"""Back the promises in PRIVACY.md with tests."""

from __future__ import annotations

import getpass
import re
import socket
import zipfile
from pathlib import Path

import pytest
from typer.testing import CliRunner

from csf_verify.cli import app
from tests.conftest import EXAMPLE

SRC = Path(__file__).resolve().parents[1] / "src" / "csf_verify"
# Only AI provider adapters may talk to a network (map/_shared/rules.md, "No provider lock-in").
NETWORK_ALLOWED = SRC / "ai" / "adapters"
# The browser page's server for `csf-verify ui`: listens on this computer only, connects nowhere.
LOCAL_SERVER = SRC / "web" / "server.py"
NETWORK_IMPORT = re.compile(
    r"^\s*(?:import|from)\s+(?:socket|ssl|http|urllib|httpx|requests|aiohttp|ftplib|smtplib)\b",
    re.MULTILINE,
)


def test_no_networking_code_outside_ai_adapters() -> None:
    """PRIVACY.md: the core checks contain no networking code."""
    offenders = [
        str(path.relative_to(SRC))
        for path in SRC.rglob("*.py")
        if NETWORK_ALLOWED not in path.parents
        and path != LOCAL_SERVER
        and NETWORK_IMPORT.search(path.read_text("utf-8"))
    ]
    assert offenders == []


def test_local_server_only_listens_on_this_computer() -> None:
    """PRIVACY.md: `csf-verify ui` serves the page to this computer only and connects nowhere."""
    text = LOCAL_SERVER.read_text("utf-8")
    assert '("127.0.0.1", candidate)' in text
    assert "0.0.0.0" not in text and "urllib" not in text and "http.client" not in text


def _output_text(folder: Path) -> str:
    parts = []
    for path in sorted(p for p in folder.iterdir() if p.is_file()):  # not example-files/
        if path.suffix == ".xlsx":
            with zipfile.ZipFile(path) as z:
                # docProps keep the input's own properties; PRIVACY.md says so.
                parts += [z.read(n).decode("utf-8") for n in z.namelist() if "docProps" not in n]
        else:
            parts.append(path.read_text("utf-8"))
    return "\n".join(parts)


@pytest.mark.parametrize("use_case", ["uc1", "uc2", "uc3"])
def test_reports_hold_no_user_machine_or_path_details(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, use_case: str
) -> None:
    """PRIVACY.md: no user name, computer name, folder path or date in the outputs."""
    monkeypatch.delenv("SOURCE_DATE_EPOCH", raising=False)
    # getpass reads these first: a distinctive name shows a leak even where the real account is
    # called "root" or "runner", words that the reports use in their own text.
    for var in ("LOGNAME", "USER", "LNAME", "USERNAME"):
        monkeypatch.setenv(var, "zqxuserprobe")
    out = tmp_path / "out"
    result = CliRunner().invoke(app, ["demo", "--use-case", use_case, "--out", str(out)])
    assert result.exit_code in (0, 1), result.output
    text = _output_text(out)
    for secret in {str(tmp_path), str(EXAMPLE), str(Path.home())}:
        assert secret not in text
    assert getpass.getuser() == "zqxuserprobe"
    for name in {getpass.getuser(), socket.gethostname()}:
        if len(name) >= 4:  # a very short name could match ordinary words
            assert not re.search(rf"\b{re.escape(name)}\b", text), name
    assert not re.search(r"\b20\d\d-\d\d-\d\dT\d\d:\d\d", text)
