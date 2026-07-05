import unittest

from acadiar.galactic.e08_compliance_rules import provision_e08_evidence_slots, generate_e08_manifest, verify_e08_manifest, rollback_drill_schema


class TestE08ComplianceManifest(unittest.TestCase):
    def test_provision_e08_slots(self):
        r = provision_e08_evidence_slots()
        self.assertIn(r.status, {'E08_PENDING_HEALTH_READINESS_LOGS', 'E08_NON_COMPLIANT_ROLLBACK_FAILURE', 'E08_NON_COMPLIANT_ROLLBACK_NOT_100_PERCENT'})
        self.assertFalse(r.e08_closed)
        self.assertTrue(r.manifest_file.endswith('E08_deployment_runbook.json'))

    def test_mock_manifest_does_not_close(self):
        r = generate_e08_manifest(real_evidence=False)
        self.assertFalse(r.e08_closed)
        self.assertNotEqual(r.status, 'E08_COMPLIANT')

    def test_synthetic_real_flags_do_not_close_without_operator_binding(self):
        r = generate_e08_manifest(real_evidence=True)
        self.assertEqual(r.status, 'E08_PENDING_REAL_DEPLOYMENT_EVIDENCE')
        self.assertFalse(r.e08_closed)
        self.assertTrue(r.rule_results['rollback_drill_passed'])
        self.assertTrue(r.rule_results['rollback_success_rate_100_percent'])
        self.assertFalse(r.rule_results['operator_bound_real_close'])

    def test_rollback_schema_contains_required_status(self):
        schema = rollback_drill_schema()
        self.assertIn('rollback_drill_status', schema)
        self.assertEqual(schema['gate'], 'E08')


if __name__ == '__main__':
    unittest.main()
