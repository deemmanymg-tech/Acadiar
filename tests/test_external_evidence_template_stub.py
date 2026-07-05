import unittest

from acadiar.runtime.external_evidence_gates import audit_external_evidence, complete_verified_external_evidence_template


class TestExternalEvidenceTemplateStub(unittest.TestCase):
    def test_complete_template_is_not_real_external_evidence(self):
        audit = audit_external_evidence(complete_verified_external_evidence_template())
        self.assertFalse(audit.all_external_evidence_gates_passed)
        self.assertFalse(audit.fully_ready_claim_allowed)
        self.assertFalse(audit.real_external_agi_validation_achieved)
        self.assertEqual(audit.gates_passed, 0)
        self.assertEqual(audit.internal_stub_demo_audit, 'failed')


if __name__ == '__main__':
    unittest.main()
