"""Check type registry: name -> (function, parameter model)."""

from __future__ import annotations

from collections.abc import Callable
from typing import Any

from csf_verify.checks import (
    allowed_prefix,
    cell_blank,
    cell_not_blank,
    citation_absent,
    citation_in_sources,
    citation_kinds_declared,
    citation_order,
    citation_required,
    citation_resolves,
    citation_scheme,
    citation_separator,
    citation_support,
    cited_record_value,
    core_id_valid,
    core_text_matches,
    cross_reference,
    default_when_uncited,
    forbidden_terms,
    list_items,
    marker_required,
    matrix_matches,
    prefix_constraint,
    record_consistency,
    register_matches_sources,
    risk_entry_as_evidence,
    row_set,
    section_mentions,
    section_present,
    selection_covered,
    sentence_limit,
    text_pattern,
    word_limit,
)
from csf_verify.checks.context import CheckContext, Missing, Params
from csf_verify.models import Finding

CheckFn = Callable[[CheckContext, dict[str, Any]], list[Finding]]
NeedsFn = Callable[[CheckContext, dict[str, Any]], list[Missing]]

_MODULES = (
    allowed_prefix,
    cell_blank,
    cell_not_blank,
    citation_absent,
    citation_in_sources,
    citation_kinds_declared,
    citation_order,
    citation_required,
    citation_resolves,
    citation_scheme,
    citation_separator,
    citation_support,
    cited_record_value,
    core_id_valid,
    core_text_matches,
    default_when_uncited,
    cross_reference,
    forbidden_terms,
    list_items,
    matrix_matches,
    marker_required,
    prefix_constraint,
    record_consistency,
    register_matches_sources,
    risk_entry_as_evidence,
    row_set,
    section_mentions,
    section_present,
    selection_covered,
    sentence_limit,
    text_pattern,
    word_limit,
)

REGISTRY: dict[str, tuple[CheckFn, type[Params]]] = {
    m.__name__.rsplit(".", 1)[-1]: (m.check, m.P) for m in _MODULES
}


def _nothing_missing(ctx: CheckContext, params: dict[str, Any]) -> list[Missing]:
    return []


def missing_inputs(name: str, ctx: CheckContext, params: dict[str, Any]) -> list[Missing]:
    """Inputs a rule of this check type needed but did not get, so it did not run (or ran in
    part). A check type that reads only the analysis has no ``needs`` function."""
    module = next(m for m in _MODULES if m.__name__.rsplit(".", 1)[-1] == name)
    needs: NeedsFn = getattr(module, "needs", _nothing_missing)
    return needs(ctx, params)


def get(name: str) -> tuple[CheckFn, type[Params]]:
    try:
        return REGISTRY[name]
    except KeyError:
        raise KeyError(
            f"unknown check type {name!r}; known: {', '.join(sorted(REGISTRY))}"
        ) from None
