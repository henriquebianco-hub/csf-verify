"""Download the part of Pyodide the browser page needs (about 10 MB), for use without internet.

Fetches the Pyodide core release from GitHub and the packages csf-verify uses (with their
dependencies) from Pyodide's download site, checking each package against the SHA-256 in
Pyodide's lock file. Run it once on a computer with internet access, copy the folder, then:

    uv run csf-verify ui --pyodide-dir <folder>

Usage: uv run python scripts/fetch_pyodide.py [folder]   (default: ./pyodide)
"""

from __future__ import annotations

import hashlib
import io
import json
import sys
import tarfile
import urllib.request
from pathlib import Path

from csf_verify.web import PYODIDE_CDN, PYODIDE_PACKAGES, PYODIDE_VERSION

CORE = (
    f"https://github.com/pyodide/pyodide/releases/download/{PYODIDE_VERSION}/"
    f"pyodide-core-{PYODIDE_VERSION}.tar.bz2"
)


def _get(url: str) -> bytes:
    with urllib.request.urlopen(url, timeout=120) as r:
        data: bytes = r.read()
    return data


def _norm(name: str) -> str:
    return name.lower().replace("_", "-")


def main(out: Path) -> None:
    out.mkdir(parents=True, exist_ok=True)
    print(f"Pyodide {PYODIDE_VERSION} core ...")
    with tarfile.open(fileobj=io.BytesIO(_get(CORE)), mode="r:bz2") as tar:
        for member in tar.getmembers():
            if not member.isfile() or not member.name.startswith("pyodide/"):
                continue
            target = out / member.name.removeprefix("pyodide/")
            if out.resolve() not in target.resolve().parents:
                raise SystemExit(f"unexpected path in the archive: {member.name}")
            target.parent.mkdir(parents=True, exist_ok=True)
            extracted = tar.extractfile(member)
            assert extracted is not None
            target.write_bytes(extracted.read())
    packages = json.loads((out / "pyodide-lock.json").read_text("utf-8"))["packages"]
    by_name = {_norm(k): k for k in packages}
    needed: set[str] = set()
    todo = list(PYODIDE_PACKAGES)
    while todo:
        name = by_name[_norm(todo.pop())]
        if name not in needed:
            needed.add(name)
            todo.extend(packages[name].get("depends", []))
    for name in sorted(needed):
        info = packages[name]
        data = _get(PYODIDE_CDN + info["file_name"])
        if hashlib.sha256(data).hexdigest() != info["sha256"]:
            raise SystemExit(f"{info['file_name']}: SHA-256 does not match Pyodide's lock file")
        (out / info["file_name"]).write_bytes(data)
        print(f"  {info['file_name']}")
    print(f"Done. Run: uv run csf-verify ui --pyodide-dir {out}")


if __name__ == "__main__":
    main(Path(sys.argv[1]) if len(sys.argv) > 1 else Path("pyodide"))
