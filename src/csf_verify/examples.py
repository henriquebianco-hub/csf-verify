"""The built-in synthetic examples (planted-mistake and clean), as run inputs.

Used by ``csf-verify demo``, the tests and the browser page, so it imports nothing the browser
build lacks (no Typer).
"""

from __future__ import annotations

import shutil
from importlib import resources
from pathlib import Path

from csf_verify.engine import RunInputs
from csf_verify.loaders import InputFile


def files_in(folder: Path) -> list[InputFile]:
    return [
        InputFile.from_path(p)
        for p in sorted(folder.iterdir())
        if p.is_file() and not p.name.startswith(".")
    ]


def example_dir(name: str = "device-lifecycle") -> Path:
    packaged = Path(str(resources.files("csf_verify"))) / "_data" / "examples" / name
    if packaged.is_dir():
        return packaged
    return Path(__file__).resolve().parents[2] / "examples" / name


DEMO_USE_CASES = ("uc1", "uc2", "uc3")
UC1_SOURCES = (
    "information-security-policy.md",
    "device-lifecycle-standard.md",
    "risk-register.csv",
)

# The files each example uses, by input role, as paths inside the example folder. This is the one
# description of the examples: ``csf-verify demo`` turns it into an ordinary ``csf-verify check``
# command on a copy of the folder, and the browser page puts the same files in its file pickers.
# A folder (``sources``) stands for every file in it.
EXAMPLE_FILES: dict[str, dict[str, tuple[str, ...]]] = {
    "uc1": {
        "analysis": ("uc1/analysis-uc1.docx",),
        "sources": tuple(f"sources/{name}" for name in UC1_SOURCES),
        "org_config": ("uc1/csf-verify.org.yaml",),
    },
    "uc2": {
        "analysis": ("analysis-uc2.xlsx",),
        "register": ("register.csv",),
        "sources": ("sources",),
        "records": ("inventory.csv",),
        "risk_register": ("sources/risk-register.csv",),
        "org_config": ("csf-verify.org.yaml",),
    },
    "uc3": {
        "analysis": ("uc3/analysis-uc3.xlsx",),
        "records": ("uc3/requirements.csv", "inventory.csv"),
        "community_profile": ("uc3/community-profile.xlsx",),
        "org_config": ("uc3/csf-verify.org.yaml",),
    },
}
CLEAN_ANALYSIS = {
    "uc1": "clean/analysis-uc1-clean.docx",
    "uc2": "clean/analysis-uc2-clean.xlsx",
    "uc3": "clean/analysis-uc3-clean.xlsx",
}
# The command-line option for each role (``analysis`` is the positional argument).
OPTION = {
    "register": "--register",
    "sources": "--sources",
    "records": "--records",
    "risk_register": "--risk-register",
    "community_profile": "--community-profile",
    "org_config": "--org-config",
}


def example_files(use_case: str = "uc2", clean: bool = False) -> dict[str, tuple[str, ...]]:
    """The example's files by role, relative to the example folder."""
    if use_case not in DEMO_USE_CASES:
        raise ValueError(f"unknown example {use_case!r}; use {', '.join(DEMO_USE_CASES)}")
    files = dict(EXAMPLE_FILES[use_case])
    if clean:
        files["analysis"] = (CLEAN_ANALYSIS[use_case],)
    return files


def check_args(use_case: str, folder: Path, clean: bool = False) -> list[str]:
    """The ``csf-verify check`` arguments that run the example from a copy in ``folder``."""
    files = example_files(use_case, clean)
    args = [str(folder / files["analysis"][0]), "--use-case", use_case]
    for role, option in OPTION.items():
        for rel in files.get(role, ()):
            args += [option, str(folder / rel)]
    return args


def example_inputs(
    use_case: str = "uc2", clean: bool = False, source_date_epoch: int | None = None
) -> RunInputs:
    """The same files as run inputs, read from the installed example folder."""
    d = example_dir()
    files = example_files(use_case, clean)

    def load(role: str) -> list[InputFile]:
        out: list[InputFile] = []
        for rel in files.get(role, ()):
            path = d / rel
            out += files_in(path) if path.is_dir() else [InputFile.from_path(path)]
        return out

    def one(role: str) -> InputFile | None:
        found = load(role)
        return found[0] if found else None

    analysis = one("analysis")
    assert analysis is not None
    return RunInputs(
        analysis=analysis,
        use_case=use_case,
        register=one("register"),
        sources=load("sources") or None,
        records=load("records"),
        risk_register=one("risk_register"),
        community_profile=one("community_profile"),
        org_config=one("org_config"),
        source_date_epoch=source_date_epoch,
    )


def demo_inputs(source_date_epoch: int | None = None, use_case: str = "uc2") -> RunInputs:
    return example_inputs(use_case, source_date_epoch=source_date_epoch)


def clean_example_inputs(use_case: str = "uc2") -> RunInputs:
    """The demo's inputs with the clean analysis (every planted mistake corrected)."""
    return example_inputs(use_case, clean=True)


def browser_example(use_case: str, clean: bool = False) -> list[dict[str, str]]:
    """The example's files for the browser page's file pickers: ``[{role, name, path}]``."""
    out = []
    for role, rels in example_files(use_case, clean).items():
        for rel in rels:
            path = example_dir() / rel
            for f in sorted(path.iterdir()) if path.is_dir() else [path]:
                if f.is_file() and not f.name.startswith("."):
                    out.append({"role": role, "name": f.name, "path": str(f)})
    return out


def copy_examples(dest: Path) -> Path:
    """Copy the example folder (inputs, READMEs and expected reports) to ``dest``."""
    shutil.copytree(
        example_dir(),
        dest,
        dirs_exist_ok=True,
        ignore=shutil.ignore_patterns("__pycache__", ".*"),
    )
    return dest
