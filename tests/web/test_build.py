"""Building and serving the browser page (csf_verify.web)."""

from __future__ import annotations

import hashlib
import io
import json
import shutil
import subprocess
import sys
import threading
import urllib.error
import urllib.request
import zipfile
from collections.abc import Iterator
from email.message import Message
from pathlib import Path

import pytest

from csf_verify import __version__
from csf_verify.report.html import script_hash
from csf_verify.web import PYODIDE_CDN, PYODIDE_PACKAGES, build_site, bundle_zip, worker_csp
from csf_verify.web.server import serve

ROOT = Path(__file__).resolve().parents[2]


def test_bundle_is_reproducible_and_holds_what_the_page_needs() -> None:
    data = bundle_zip()
    assert data == bundle_zip()
    names = zipfile.ZipFile(io.BytesIO(data)).namelist()
    for prefix in ("csf_verify/", "openpyxl/", "et_xmlfile/", "docx/", "pypdf/"):
        assert any(n.startswith(prefix) for n in names), prefix
    assert "csf_verify/browser.py" in names
    assert "csf_verify/_data/profiles/sp1353-ipd/uc1.yaml" in names
    assert "csf_verify/_data/examples/device-lifecycle/uc1/analysis-uc1.docx" in names
    assert not any("/expected" in n or n.endswith(".pyc") for n in names)
    assert not any(n.startswith("csf_verify/web/") for n in names)
    assert not any(n.startswith(("rapidfuzz/", "typer/")) for n in names)


def test_site_has_the_page_bundle_config_and_licenses(tmp_path: Path) -> None:
    site = build_site(tmp_path / "site")
    for name in ("index.html", "app.js", "app.css", "worker.js", "csf-verify-bundle.zip"):
        assert (site / name).is_file(), name
    config = json.loads((site / "config.json").read_text("utf-8"))
    bundle = (site / "csf-verify-bundle.zip").read_bytes()
    assert config == {
        "pyodideIndexURL": PYODIDE_CDN,
        "packages": list(PYODIDE_PACKAGES),
        "version": __version__,
        "bundle": f"csf-verify-bundle.zip?v={hashlib.sha256(bundle).hexdigest()[:12]}",
    }
    page = (site / "index.html").read_text("utf-8")
    js = (ROOT / "src/csf_verify/report/html/report.js").read_text("utf-8")
    assert script_hash(js) in page and "__REPORT_SCRIPT_HASH__" not in page
    licenses = sorted(p.name for p in (site / "licenses").iterdir())
    assert licenses == [
        "et_xmlfile.txt",
        "index.html",
        "openpyxl.txt",
        "pypdf.txt",
        "python-docx.txt",
    ]
    assert all("Copyright" in (site / "licenses" / n).read_text("utf-8") for n in licenses[:1])


def test_every_file_the_page_loads_is_named_with_its_content_hash(tmp_path: Path) -> None:
    """A browser that cached an earlier release's files must not mix them with this page: the
    styles, script, worker and checker are loaded by URLs that change with their content."""

    def stamp(name: str) -> str:
        return f"{name}?v={hashlib.sha256((site / name).read_bytes()).hexdigest()[:12]}"

    site = build_site(tmp_path / "site")
    page = (site / "index.html").read_text("utf-8")
    assert f'href="{stamp("app.css")}"' in page and f'src="{stamp("app.js")}"' in page
    assert f'new Worker("{stamp("worker.js")}"' in (site / "app.js").read_text("utf-8")
    assert f'<span id="version">{__version__}</span>' in page and "__VERSION__" not in page
    worker = (site / "worker.js").read_text("utf-8")
    assert 'fetch("config.json", { cache: "no-cache" })' in worker and "config.bundle" in worker


def test_page_makes_no_third_party_requests_of_its_own() -> None:
    """PRIVACY.md: the browser page loads nothing from the internet itself (its policy allows only
    its own origin); only its worker downloads Pyodide."""
    static = ROOT / "src/csf_verify/web/static"
    for name in ("index.html", "app.js", "app.css"):
        assert "https://" not in (static / name).read_text("utf-8"), name
    page = (static / "index.html").read_text("utf-8")
    assert "default-src 'self'" in page and "connect-src 'self'" in page


def test_worker_policy() -> None:
    assert worker_csp() == (
        "default-src 'none'; script-src 'self' https://cdn.jsdelivr.net 'wasm-unsafe-eval'; "
        "connect-src 'self' https://cdn.jsdelivr.net"
    )
    assert "https" not in worker_csp("pyodide/")


@pytest.fixture
def server(tmp_path: Path) -> Iterator[str]:
    site = build_site(tmp_path / "site", "pyodide/")
    local = tmp_path / "pyodide"
    local.mkdir()
    (local / "pyodide.mjs").write_text("export {};\n", "utf-8")
    (tmp_path / "secret.txt").write_text("not served", "utf-8")
    httpd = serve(site, 8800, local, worker_csp("pyodide/"))
    thread = threading.Thread(target=httpd.serve_forever, daemon=True)
    thread.start()
    yield f"http://127.0.0.1:{httpd.server_address[1]}"
    httpd.shutdown()
    httpd.server_close()


def _get(url: str) -> tuple[int, Message, bytes]:
    try:
        with urllib.request.urlopen(url) as r:
            return r.status, r.headers, r.read()
    except urllib.error.HTTPError as e:
        return e.code, e.headers, b""


def test_server_listens_on_this_computer_only(server: str) -> None:
    assert server.startswith("http://127.0.0.1:")
    status, headers, body = _get(server + "/")
    assert status == 200
    assert b"Check an AI-generated CSF 2.0 analysis made with an SP 1353 prompt" in body
    assert headers["Cache-Control"] == "no-store"
    assert headers["Referrer-Policy"] == "no-referrer"


def test_server_sends_the_worker_policy_and_module_types(server: str) -> None:
    status, headers, _ = _get(server + "/worker.js")
    assert status == 200
    assert headers["Content-Type"].startswith("text/javascript")
    assert "wasm-unsafe-eval" in headers["Content-Security-Policy"]
    status, headers, _ = _get(server + "/pyodide/pyodide.mjs")
    assert status == 200 and headers["Content-Type"].startswith("text/javascript")


def test_server_does_not_leave_the_local_pyodide_folder(server: str) -> None:
    status, _, body = _get(server + "/pyodide/..%2Fsecret.txt")
    assert status == 404 and b"not served" not in body
    status, _, body = _get(server + "/pyodide/../secret.txt")
    assert b"not served" not in body


def test_server_moves_to_the_next_port_when_taken(tmp_path: Path) -> None:
    site = build_site(tmp_path / "site")
    first = serve(site, 8820)
    try:
        second = serve(site, first.server_address[1])
        assert second.server_address[1] != first.server_address[1]
        second.server_close()
    finally:
        first.server_close()


@pytest.mark.skipif(sys.platform == "win32", reason="POSIX shell launcher")
def test_launcher_without_python_links_to_the_downloads(tmp_path: Path) -> None:
    bin_dir = tmp_path / "bin"
    bin_dir.mkdir()
    for tool in ("dirname", "cat"):
        found = shutil.which(tool)
        assert found
        (bin_dir / tool).symlink_to(found)
    result = subprocess.run(
        ["/bin/sh", str(ROOT / "csf-verify-ui.sh")],
        env={"PATH": str(bin_dir)},
        capture_output=True,
        text=True,
    )
    assert result.returncode == 1
    assert "https://www.python.org/downloads/" in result.stderr
    assert "https://docs.astral.sh/uv/" in result.stderr


def test_windows_launcher_has_the_same_links() -> None:
    text = (ROOT / "csf-verify-ui.cmd").read_text("utf-8")
    assert "https://www.python.org/downloads/" in text
    assert "https://docs.astral.sh/uv/getting-started/installation/" in text
    assert "csf-verify ui" in text


def test_ui_command_writes_the_site(tmp_path: Path) -> None:
    from typer.testing import CliRunner

    from csf_verify.cli import app

    result = CliRunner().invoke(app, ["ui", "--out", str(tmp_path / "site")])
    assert result.exit_code == 0, result.output
    assert (tmp_path / "site" / "index.html").is_file()
    local = CliRunner().invoke(
        app, ["ui", "--out", str(tmp_path / "local"), "--pyodide-dir", str(tmp_path)]
    )
    assert local.exit_code == 0, local.output
    config = json.loads((tmp_path / "local" / "config.json").read_text("utf-8"))
    assert config["pyodideIndexURL"] == "pyodide/"
