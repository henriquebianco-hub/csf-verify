"""Check type registry: name -> (function, parameter model)."""

from __future__ import annotations

from collections.abc import Callable
from typing import Any

from csf_verify.checks import (
    allowed_prefix,
    cell_blank,
    cell_not_blank,
    citation_required,
    citation_resolves,
    core_id_valid,
    core_text_matches,
    cross_reference,
    forbidden_terms,
    marker_required,
    prefix_constraint,
    record_consistency,
    register_matches_sources,
    risk_entry_as_evidence,
    row_set,
    section_present,
    word_limit,
)
from csf_verify.checks.context import CheckContext, Params
from csf_verify.models import Finding

CheckFn = Callable[[CheckContext, dict[str, Any]], list[Finding]]

_MODULES = (
    allowed_prefix,
    cell_blank,
    cell_not_blank,
    citation_required,
    citation_resolves,
    core_id_valid,
    core_text_matches,
    cross_reference,
    forbidden_terms,
    marker_required,
    prefix_constraint,
    record_consistency,
    register_matches_sources,
    risk_entry_as_evidence,
    row_set,
    section_present,
    word_limit,
)

REGISTRY: dict[str, tuple[CheckFn, type[Params]]] = {
    m.__name__.rsplit(".", 1)[-1]: (m.check, m.P) for m in _MODULES
}


def get(name: str) -> tuple[CheckFn, type[Params]]:
    try:
        return REGISTRY[name]
    except KeyError:
        raise KeyError(
            f"unknown check type {name!r}; known: {', '.join(sorted(REGISTRY))}"
        ) from None
