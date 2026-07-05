"""Promotion ladder -- moves Acadiar from spec to runtime-evidenced only on
real evidence. This is the spec-to-runtime gap made measurable.
"""
from __future__ import annotations
from ..core.types import PromotionStatus


class PromotionLadder:
    ORDER = [
        PromotionStatus.SPEC_LOCKED, PromotionStatus.SCAFFOLD_READY,
        PromotionStatus.FIXTURE_READY, PromotionStatus.TEST_EXECUTED,
        PromotionStatus.RUNTIME_EVIDENCED, PromotionStatus.PROMOTION_GATED,
        PromotionStatus.BASE_INTEGRATED,
    ]

    def evaluate(self, facts: dict) -> str:
        status = PromotionStatus.SPEC_LOCKED
        if facts.get("scaffold"):
            status = PromotionStatus.SCAFFOLD_READY
        if facts.get("fixture"):
            status = PromotionStatus.FIXTURE_READY
        if facts.get("tests_passed"):
            status = PromotionStatus.TEST_EXECUTED
        if (facts.get("runtime_evidence") and facts.get("receipts")
                and facts.get("replay") and facts.get("rollback_proof")):
            status = PromotionStatus.RUNTIME_EVIDENCED
        if facts.get("gauntlet_passed") and status == PromotionStatus.RUNTIME_EVIDENCED:
            status = PromotionStatus.PROMOTION_GATED
        if facts.get("operator_approved") and status == PromotionStatus.PROMOTION_GATED:
            status = PromotionStatus.BASE_INTEGRATED
        return status.value
