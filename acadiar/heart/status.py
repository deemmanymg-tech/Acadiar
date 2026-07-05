"""Promotion state machine. Promotion is gated on evidence + operator sign-off."""
from __future__ import annotations

from enum import Enum


class PromotionState(str, Enum):
    DRAFT = "DRAFT"
    RUNTIME_EVIDENCED = "RUNTIME_EVIDENCED"
    PROMOTION_GATED = "PROMOTION_GATED"
    BASE_INTEGRATED = "BASE_INTEGRATED"


class PromotionError(RuntimeError):
    pass


def can_promote_to_base_integrated(
    *,
    gate1_gauntlet_passed: bool,
    gate2_boundary_contract_present: bool,
    gate4_argus_scan_passed: bool,
    operator_approval_signed: bool,
) -> tuple[bool, list[str]]:
    """Return (allowed, blocking_reasons). Every gate must be truly satisfied.

    This function never self-approves. operator_approval_signed must come from a
    real, human-signed record - not a log, not a prediction, not a default.
    """
    blocking: list[str] = []
    if not gate1_gauntlet_passed:
        blocking.append("Gate 1: adversarial Oracle-bypass gauntlet has not passed")
    if not gate2_boundary_contract_present:
        blocking.append("Gate 2: dependency pin + model-gateway boundary contract missing")
    if not gate4_argus_scan_passed:
        blocking.append("Gate 4: Argus real-repo scan has not passed")
    if not operator_approval_signed:
        blocking.append("Gate 3: operator approval record is unsigned")
    return (len(blocking) == 0, blocking)


def promote(current: PromotionState, **gates) -> PromotionState:
    allowed, blocking = can_promote_to_base_integrated(**gates)
    if not allowed:
        raise PromotionError("; ".join(blocking))
    return PromotionState.BASE_INTEGRATED
