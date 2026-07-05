"""Promotion ladder -- moves Acadiar from spec to runtime-evidenced only on
real evidence, then blocks fully-ready/external-validation claims until v16.29
external evidence gates pass.
"""
from __future__ import annotations

from ..core.types import PromotionStatus
from .external_evidence_gates import audit_external_evidence
from .saas_release import audit_saas_release_readiness


class PromotionLadder:
    ORDER = [
        PromotionStatus.SPEC_LOCKED,
        PromotionStatus.SCAFFOLD_READY,
        PromotionStatus.FIXTURE_READY,
        PromotionStatus.TEST_EXECUTED,
        PromotionStatus.RUNTIME_EVIDENCED,
        PromotionStatus.PROMOTION_GATED,
        PromotionStatus.BASE_INTEGRATED,
        PromotionStatus.EXTERNAL_EVIDENCE_GATE_READY,
        PromotionStatus.EXTERNALLY_VALIDATED,
        PromotionStatus.DEPLOYMENT_VALIDATED,
        PromotionStatus.FULLY_READY_CLAIM_ALLOWED,
        PromotionStatus.SAAS_RELEASE_CANDIDATE,
        PromotionStatus.SAAS_PRODUCTION_READY,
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

        # v16.29 merge: readiness to accept external evidence is not the same
        # as external validation. Move above BASE_INTEGRATED only as a gate-ready
        # claim unless every real external evidence gate passes.
        if status == PromotionStatus.BASE_INTEGRATED and facts.get("external_evidence_gates_ready"):
            audit = audit_external_evidence(facts.get("external_evidence") or {})
            if audit.all_external_evidence_gates_passed:
                if facts.get("deployment_validated"):
                    status = PromotionStatus.DEPLOYMENT_VALIDATED
                elif facts.get("fully_ready_claim_requested"):
                    # Fully-ready remains blocked until deployment validation is also real.
                    status = PromotionStatus.EXTERNALLY_VALIDATED
                else:
                    status = PromotionStatus.EXTERNALLY_VALIDATED
            else:
                status = PromotionStatus.EXTERNAL_EVIDENCE_GATE_READY

        # v16.30 SaaS release readiness: release-candidate is allowed only when
        # all SaaS gates pass. Production-ready remains blocked until external
        # validation and deployment validation are real.
        if facts.get("saas_release_requested"):
            saas = audit_saas_release_readiness(
                facts.get("saas_artifacts") or {},
                facts.get("external_evidence") or {},
                production_deployment_validated=bool(facts.get("production_deployment_validated")),
            )
            if saas.saas_production_ready:
                status = PromotionStatus.SAAS_PRODUCTION_READY
            elif saas.saas_release_candidate:
                status = PromotionStatus.SAAS_RELEASE_CANDIDATE
            else:
                status = PromotionStatus.EXTERNAL_EVIDENCE_GATE_READY
        return status.value
