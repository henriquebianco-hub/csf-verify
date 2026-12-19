"""The browser page: build it into a folder, and serve it on this computer (``csf-verify ui``).

The page runs the same Python checks in the browser through Pyodide (Python compiled to
WebAssembly). ``build_site`` writes the page, a zip of csf-verify and its pure-Python
dependencies, the licenses of what that zip contains, and ``config.json`` naming where
Pyodide is loaded from. The files you check never leave the browser tab.
"""

from __future__ import annotations

import hashlib
import io
import json
import shutil
import zipfile
from importlib import metadata, resources
from pathlib import Path

from csf_verify.report.html import script_hash

PYODIDE_VERSION = "314.0.8"
PYODIDE_CDN = f"https://cdn.jsdelivr.net/pyodide/v{PYODIDE_VERSION}/full/"
# Packages Pyodide ships (loaded with pyodide.loadPackage, dependencies included) and the
# modules each provides. The compiled ones (pydantic-core, lxml, PyYAML, MarkupSafe) must come
# from here.
PYODIDE_PACKAGES = {
    "pydantic": ("pydantic", "pydantic_core", "annotated_types", "typing_inspection"),
    "pyyaml": ("yaml",),
    "jinja2": ("jinja2",),
    "markupsafe": ("markupsafe",),
    "lxml": ("lxml",),
    "typing-extensions": ("typing_extensions",),
}
# Pure-Python packages zipped from this installation: module -> distribution.
BUNDLED = {
    "csf_verify": "csf-verify",
    "openpyxl": "openpyxl",
    "et_xmlfile": "et_xmlfile",
    "docx": "python-docx",
    "pypdf": "pypdf",
}
SKIP_DIRS = {"__pycache__", "tests", "web"}
FIXED_TIME = (2026, 1, 1, 0, 0, 0)


def _package_dir(module: str) -> Path:
    return Path(str(resources.files(module)))


def _add_tree(zf: zipfile.ZipFile, root: Path, arcroot: str, skip: set[str]) -> None:
    for path in sorted(root.rglob("*")):
        rel = path.relative_to(root)
        skipped = any(part in skip or part.startswith("expected") for part in rel.parts)
        if path.is_dir() or skipped or path.suffix == ".pyc":
            continue
        info = zipfile.ZipInfo(f"{arcroot}/{rel.as_posix()}", date_time=FIXED_TIME)
        info.compress_type = zipfile.ZIP_DEFLATED
        zf.writestr(info, path.read_bytes())


def bundle_zip() -> bytes:
    """csf-verify (with its profiles and examples) and the pure-Python dependencies, as a zip
    to unpack onto Pyodide's ``sys.path``. Same bytes for the same installation."""
    out = io.BytesIO()
    with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as zf:
        for module in BUNDLED:
            _add_tree(zf, _package_dir(module), module, SKIP_DIRS)
        own = _package_dir("csf_verify")
        if not (own / "_data").is_dir():  # a checkout: data lives at the repository root
            repo = own.parents[1]
            _add_tree(zf, repo / "profiles", "csf_verify/_data/profiles", set())
            examples = repo / "examples" / "device-lifecycle"
            _add_tree(zf, examples, "csf_verify/_data/examples/device-lifecycle", set())
    return out.getvalue()


def license_texts() -> dict[str, str]:
    """distribution name -> its license file(s), for the packages in the bundle."""
    texts: dict[str, str] = {}
    for dist_name in sorted(set(BUNDLED.values()) - {"csf-verify"}):
        dist = metadata.distribution(dist_name)
        parts = [
            f.read_text("utf-8") or ""
            for f in dist.files or []
            if "LICEN" in f.name.upper() or "COPYING" in f.name.upper()
        ]
        texts[dist_name] = f"{dist_name} {dist.version}\n\n" + "\n\n".join(p for p in parts if p)
    return texts


def worker_csp(pyodide_url: str = PYODIDE_CDN) -> str:
    """Content-Security-Policy for the worker: Python code and packages only from this page and
    Pyodide's location, and nothing else reachable."""
    origin = "/".join(pyodide_url.split("/")[:3]) if pyodide_url.startswith("https://") else ""
    extra = f" {origin}" if origin else ""
    return (
        f"default-src 'none'; script-src 'self'{extra} 'wasm-unsafe-eval'; "
        f"connect-src 'self'{extra}"
    )


def _stamp(data: bytes) -> str:
    """A short content hash, added to a file's URL so a browser never mixes a cached file
    from an earlier release with the files of this one."""
    return hashlib.sha256(data).hexdigest()[:12]


def build_site(out: Path, pyodide_url: str = PYODIDE_CDN) -> Path:
    """Write the page into ``out`` and return it."""
    from csf_verify import __version__

    out.mkdir(parents=True, exist_ok=True)
    static = _package_dir("csf_verify.web") / "static"
    for path in sorted(static.iterdir()):
        if path.is_file():
            shutil.copyfile(path, out / path.name)
    # Every file the page loads is named with its content hash (app.css?v=...), so a browser
    # that kept the files of an earlier release in its cache fetches the new ones instead of
    # mixing old styles, script or checker with the new page. GitHub Pages lets browsers
    # cache each file for 10 minutes.
    worker = f"worker.js?v={_stamp((out / 'worker.js').read_bytes())}"
    app_js = out / "app.js"
    app_js.write_text(
        app_js.read_text("utf-8").replace('new Worker("worker.js"', f'new Worker("{worker}"'),
        encoding="utf-8",
    )
    # The report opens in a tab made from its bytes, and such a tab takes this page's policy:
    # allow the report's one script by its hash, as the report does.
    page = out / "index.html"
    report_js = (_package_dir("csf_verify.report.html") / "report.js").read_text("utf-8")
    html = (
        page.read_text("utf-8")
        .replace("__REPORT_SCRIPT_HASH__", script_hash(report_js))
        .replace("__VERSION__", __version__)
        .replace('href="app.css"', f'href="app.css?v={_stamp((out / "app.css").read_bytes())}"')
        .replace('src="app.js"', f'src="app.js?v={_stamp(app_js.read_bytes())}"')
    )
    page.write_text(html, encoding="utf-8")
    bundle = bundle_zip()
    (out / "csf-verify-bundle.zip").write_bytes(bundle)
    config = {
        "pyodideIndexURL": pyodide_url,
        "packages": list(PYODIDE_PACKAGES),
        "version": __version__,
        "bundle": f"csf-verify-bundle.zip?v={_stamp(bundle)}",
    }
    (out / "config.json").write_text(json.dumps(config, indent=2) + "\n", encoding="utf-8")
    lic = out / "licenses"
    lic.mkdir(exist_ok=True)
    items = []
    for name, text in license_texts().items():
        (lic / f"{name}.txt").write_text(text, encoding="utf-8")
        items.append(f'<li><a href="{name}.txt">{name}</a></li>')
    (lic / "index.html").write_text(
        '<!DOCTYPE html>\n<html lang="en"><head><meta charset="utf-8">'
        "<title>Licenses</title></head><body><h1>Licenses of the bundled components</h1>"
        "<p>The page bundles these packages with csf-verify (Apache-2.0). Pyodide (MPL-2.0) "
        "is loaded separately.</p><ul>" + "".join(items) + "</ul></body></html>\n",
        encoding="utf-8",
    )
    return out
