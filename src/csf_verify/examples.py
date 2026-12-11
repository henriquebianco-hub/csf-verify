"""The built-in synthetic examples (planted-mistake and clean), as run inputs.

Used by ``csf-verify demo``, the tests and the browser page, so it imports nothing the browser
build lacks (no Typer).
"""

from __future__ import annotations

import dataclasses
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


def demo_inputs(source_date_epoch: int | None = None, use_case: str = "uc2") -> RunInputs:
    d = example_dir()
    if use_case == "uc1":
        u = d / "uc1"
        return RunInputs(
            analysis=InputFile.from_path(u / "analysis-uc1.docx"),
            use_case="uc1",
            sources=[InputFile.from_path(d / "sources" / name) for name in UC1_SOURCES],
            org_config=InputFile.from_path(u / "csf-verify.org.yaml"),
            source_date_epoch=source_date_epoch,
        )
    if use_case == "uc3":
        u = d / "uc3"
        return RunInputs(
            analysis=InputFile.from_path(u / "analysis-uc3.xlsx"),
            use_case="uc3",
            records=[
                InputFile.from_path(u / "requirements.csv"),
                InputFile.from_path(d / "inventory.csv"),
            ],
            org_config=InputFile.from_path(u / "csf-verify.org.yaml"),
            source_date_epoch=source_date_epoch,
        )
    return RunInputs(
        analysis=InputFile.from_path(d / "analysis-uc2.xlsx"),
        register=InputFile.from_path(d / "register.csv"),
        sources=files_in(d / "sources"),
        records=[InputFile.from_path(d / "inventory.csv")],
        risk_register=InputFile.from_path(d / "sources" / "risk-register.csv"),
        org_config=InputFile.from_path(d / "csf-verify.org.yaml"),
        source_date_epoch=source_date_epoch,
    )


def clean_example_inputs(use_case: str = "uc2") -> RunInputs:
    """The demo's inputs with the clean analysis (every planted mistake corrected)."""
    suffix = ".docx" if use_case == "uc1" else ".xlsx"
    analysis = example_dir() / "clean" / f"analysis-{use_case}-clean{suffix}"
    return dataclasses.replace(
        demo_inputs(use_case=use_case), analysis=InputFile.from_path(analysis)
    )
