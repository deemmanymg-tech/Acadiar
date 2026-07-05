import unittest

from acadiar.runtime.external_evidence_gates import (
    REQUIRED_SCHEMAS,
    audit_external_evidence,
    complete_verified_external_evidence_template,
    empty_audit,
)
from acadiar.runtime.promotion import PromotionLadder


class TestExternalEvidenceGates(unittest.TestCase):
    def test_empty_external_audit_blocks_fully_ready_claims(self):
        audit = empty_audit()
        self.assertTrue(audit.ready_to_accept_external_evidence)
        self.assertFalse(audit.real_external_evidence_supplied)
        self.assertFalse(audit.fully_ready_claim_allowed)
        self.assertFalse(audit.external_validation_claim)
        self.assertFalse(audit.real_agi_claim)
        self.assertFalse(audit.fabricated_external_results)
        self.assertEqual(audit.gates_passed, 0)

    def test_internal_stub_demo_audit_fails(self):
        evidence = {gate: {field: "internal stub demo" for field in fields}
                    for gate, fields in REQUIRED_SCHEMAS.items()}
        audit = audit_external_evidence(evidence)
        self.assertEqual(audit.internal_stub_demo_audit, "failed")
        self.assertFalse(audit.all_external_evidence_gates_passed)
        self.assertFalse(audit.fully_ready_claim_allowed)

    def test_complete_verified_external_evidence_passes_all_gates(self):
        evidence = {gate: {field: f"real-{gate}-{field}" for field in fields}
                    for gate, fields in REQUIRED_SCHEMAS.items()}
        audit = audit_external_evidence(evidence)
        self.assertEqual(audit.gates_passed, 6)
        self.assertTrue(audit.all_external_evidence_gates_passed)
        self.assertTrue(audit.real_external_agi_validation_achieved)
        self.assertTrue(audit.external_validation_claim)

    def test_promotion_ladder_merges_external_gate_without_overclaim(self):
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
            "external_evidence": {},
        }
        self.assertEqual(PromotionLadder().evaluate(facts), "EXTERNAL_EVIDENCE_GATE_READY")


if __name__ == "__main__":
    unittest.main()
