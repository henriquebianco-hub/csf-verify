from __future__ import annotations

import json
import sys

import jsonschema
import yaml

from csf_verify.profiles import available_profiles
from tests.conftest import EXAMPLE, ROOT

sys.path.insert(0, str(ROOT / "scripts"))
import gen_schemas

SCHEMAS = ROOT / "schemas"


def test_committed_schemas_are_current() -> None:
    for name, data in gen_schemas.generated().items():
        committed = json.loads((SCHEMAS / name).read_text("utf-8"))
        assert committed == json.loads(json.dumps(data)), (
            f"schemas/{name} is stale; run scripts/gen_schemas.py"
        )


def test_profiles_validate_against_schema() -> None:
    schema = json.loads((SCHEMAS / "profile.schema.json").read_text("utf-8"))
    for path in available_profiles().values():
        jsonschema.validate(
            json.loads(json.dumps(yaml.safe_load(path.read_text("utf-8")), default=str)), schema
        )


def test_bad_params_fail_schema() -> None:
    schema = json.loads((SCHEMAS / "profile.schema.json").read_text("utf-8"))
    doc = yaml.safe_load((ROOT / "profiles/sp1353-ipd/uc2.yaml").read_text("utf-8"))
    doc["rules"][0]["params"] = {"bogus": 1}
    try:
        jsonschema.validate(json.loads(json.dumps(doc, default=str)), schema)
    except jsonschema.ValidationError:
        return
    raise AssertionError("schema accepted unknown params")


def test_findings_and_org_config_validate() -> None:
    for folder in (EXAMPLE, EXAMPLE / "uc3"):
        findings = json.loads((folder / "expected" / "findings.json").read_text("utf-8"))
        jsonschema.validate(
            findings, json.loads((SCHEMAS / "findings.schema.json").read_text("utf-8"))
        )
        org = yaml.safe_load((folder / "csf-verify.org.yaml").read_text("utf-8"))
        jsonschema.validate(
            json.loads(json.dumps(org, default=str)),
            json.loads((SCHEMAS / "org-config.schema.json").read_text("utf-8")),
        )


def test_rule_docs_are_current() -> None:
    import gen_rule_docs

    from csf_verify.profiles import load_profile

    for pid in available_profiles():
        page = ROOT / "docs" / "rules" / f"{pid}.md"
        assert page.read_text("utf-8") == gen_rule_docs.profile_page(load_profile(pid)), (
            f"{page.name} is stale; run scripts/gen_rule_docs.py"
        )


def test_validation_page_is_current() -> None:
    import gen_validation

    page = ROOT / "docs" / "validation.md"
    assert page.read_text("utf-8") == gen_validation.page(), (
        "docs/validation.md is stale; run scripts/gen_validation.py"
    )
