import unittest

from acadiar.runtime.saas_release import (
    REQUIRED_SAAS_SCHEMAS,
    audit_saas_release_readiness,
)
from acadiar.runtime.external_evidence_gates import REQUIRED_SCHEMAS as EXTERNAL_SCHEMAS
from acadiar.runtime.promotion import PromotionLadder


def complete_saas_artifacts():
    return {gate: {field: f"real-{gate}-{field}" for field in fields}
            for gate, fields in REQUIRED_SAAS_SCHEMAS.items()}


def complete_external_evidence():
    return {gate: {field: f"real-{gate}-{field}" for field in fields}
            for gate, fields in EXTERNAL_SCHEMAS.items()}


class TestSaaSReleaseReadiness(unittest.TestCase):
    def test_empty_saas_artifacts_block_release(self):
        audit = audit_saas_release_readiness({})
        self.assertEqual(audit.status, "SAAS_RELEASE_BLOCKED")
        self.assertEqual(audit.gates_passed, 0)
        self.assertFalse(audit.saas_release_candidate)
        self.assertFalse(audit.production_claim_allowed)
        self.assertEqual(audit.exponential_readiness_multiplier, 1)

    def test_complete_saas_artifacts_create_release_candidate_not_production(self):
        audit = audit_saas_release_readiness(complete_saas_artifacts())
        self.assertEqual(audit.gates_passed, 12)
        self.assertTrue(audit.saas_release_candidate)
        self.assertFalse(audit.saas_production_ready)
        self.assertFalse(audit.production_claim_allowed)
        self.assertEqual(audit.status, "SAAS_RELEASE_CANDIDATE_EXTERNAL_VALIDATION_REQUIRED")

    def test_production_ready_requires_external_and_deployment_validation(self):
        audit = audit_saas_release_readiness(
            complete_saas_artifacts(),
            complete_external_evidence(),
            production_deployment_validated=True,
        )
        self.assertTrue(audit.saas_production_ready)
        self.assertTrue(audit.production_claim_allowed)
        self.assertEqual(audit.status, "SAAS_PRODUCTION_READY")

    def test_promotion_ladder_exposes_saas_release_candidate(self):
        facts = {
            "scaffold": True,
            "fixture": True,
            "tests_passed": True,
            "runtime_evidence": True,
            "receipts": True,
            "replay": True,
            "rollback_proof": True,
            "gauntlet_passed": True,
            "operator_approved": True,
            "external_evidence_gates_ready": True,
            "saas_release_requested": True,
            "saas_artifacts": complete_saas_artifacts(),
            "external_evidence": {},
        }
        self.assertEqual(PromotionLadder().evaluate(facts), "SAAS_RELEASE_CANDIDATE")


if __name__ == "__main__":
    unittest.main()
