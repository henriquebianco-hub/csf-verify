"""Per-organization configuration (``csf-verify.org.yaml``).

Organization specifics never go in a baseline profile: citation keys, the risk register's column
names, the assessment date and declared comparisons against the system of record live here.
"""

from __future__ import annotations

import re
from datetime import date
from typing import Literal

import yaml
from pydantic import BaseModel, ConfigDict, Field, field_validator

from csf_verify.profiles import CitationsSpec
from csf_verify.regex_safety import problem as regex_problem


class _Strict(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)


class RiskRegisterSpec(_Strict):
    """Column names to look for in the organization's risk register (first match wins)."""

    id_columns: list[str] = Field(default_factory=lambda: ["id", "ID", "Risk ID", "risk_id"])
    status_columns: list[str] = Field(default_factory=lambda: ["status", "Status"])


class RecordCheck(_Strict):
    """A declared comparison between a claim in the analysis and the system of record.

    When a cell in ``columns`` matches ``claim_pattern`` (and, if given, its row is one of
    ``outcome_ids``), every record in ``record_set`` that passes ``where`` must satisfy
    ``field <op> value``. ``value`` may be ``{assessment_date}``.
    """

    id: str
    description: str
    record_set: str
    columns: list[str]
    claim_pattern: str
    outcome_ids: list[str] = Field(default_factory=list)
    where: dict[str, str] = Field(default_factory=dict)
    field: str
    op: Literal["date_on_or_after", "date_after", "equals", "not_equals", "in", "not_in"]
    value: str | list[str]
    record_id_field: str = "id"

    @field_validator("claim_pattern")
    @classmethod
    def _claim_pattern_compiles(cls, v: str) -> str:
        issue = regex_problem(v)
        if issue is not None:
            raise ValueError(f"claim_pattern {issue}")
        try:
            re.compile(v)
        except re.error as exc:
            raise ValueError(
                f"claim_pattern {v!r} is not a valid regular expression: {exc}"
            ) from exc
        return v


class OrgConfig(_Strict):
    organization: str = ""
    assessment_date: date | None = None
    citations: CitationsSpec | None = None
    risk_register: RiskRegisterSpec = Field(default_factory=RiskRegisterSpec)
    record_checks: list[RecordCheck] = Field(default_factory=list)


def load_org_config_bytes(data: bytes) -> OrgConfig:
    raw = yaml.safe_load(data.decode("utf-8")) or {}
    return OrgConfig.model_validate(raw)
