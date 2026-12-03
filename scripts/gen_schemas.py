"""Generate schemas/profile.schema.json and schemas/findings.schema.json from the models.

The profile schema documents each check type's parameters: a rule whose ``check`` is X must have
``params`` matching X's parameter model. tests/test_schemas.py fails if the committed files
differ from what this script writes.

Usage: uv run python scripts/gen_schemas.py
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from csf_verify.checks.registry import REGISTRY
from csf_verify.config import OrgConfig
from csf_verify.models import FindingsReport
from csf_verify.profiles import Profile

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "schemas"


def profile_schema() -> dict[str, Any]:
    schema = Profile.model_json_schema()
    schema["$schema"] = "https://json-schema.org/draft/2020-12/schema"
    schema["title"] = "csf-verify profile"
    defs = schema["$defs"]
    rule = defs["RuleSpec"]
    rule["properties"]["check"]["enum"] = sorted(REGISTRY)
    branches = []
    for name, (_, params) in sorted(REGISTRY.items()):
        p = params.model_json_schema(ref_template="#/$defs/{model}")
        for key, value in p.pop("$defs", {}).items():
            defs[key] = value
        p["description"] = " ".join((params.__doc__ or "").split())
        defs[f"params_{name}"] = p
        branches.append(
            {
                "if": {"properties": {"check": {"const": name}}},
                "then": {"properties": {"params": {"$ref": f"#/$defs/params_{name}"}}},
            }
        )
    rule["allOf"] = branches
    return schema


def write(name: str, data: dict[str, Any]) -> None:
    (OUT / name).write_text(json.dumps(data, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(f"wrote schemas/{name}")


def generated() -> dict[str, dict[str, Any]]:
    findings = FindingsReport.model_json_schema()
    findings["$schema"] = "https://json-schema.org/draft/2020-12/schema"
    findings["title"] = "csf-verify findings report"
    org = OrgConfig.model_json_schema()
    org["$schema"] = "https://json-schema.org/draft/2020-12/schema"
    org["title"] = "csf-verify organization config (csf-verify.org.yaml)"
    return {
        "profile.schema.json": profile_schema(),
        "findings.schema.json": findings,
        "org-config.schema.json": org,
    }


def main() -> None:
    OUT.mkdir(exist_ok=True)
    for name, data in generated().items():
        write(name, data)


if __name__ == "__main__":
    main()
