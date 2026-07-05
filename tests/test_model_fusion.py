import unittest

from acadiar.runtime.model_fusion import MODEL_ROLES, audit_fusion_readiness, route_task


class TestModelFusion(unittest.TestCase):
    def test_all_requested_model_lanes_registered(self):
        for lane in (
            'claude-fable-5', 'claude-sonnet-5', 'gpt-5.5', 'gpt-5.6-sol', 'deepseek-v4-pro',
            'grok-build-0.1', 'grok-4.3', 'gemini-3.5-flash',
        ):
            self.assertIn(lane, MODEL_ROLES)

    def test_fusion_is_release_candidate_not_production_without_external_proof(self):
        audit = audit_fusion_readiness()
        self.assertTrue(audit.public_release_candidate_today)
        self.assertFalse(audit.public_production_ready_today)
        self.assertFalse(audit.production_claim_allowed)

    def test_sol_lane_is_restricted_proposal_only(self):
        role = MODEL_ROLES['gpt-5.6-sol']
        self.assertIn('limited_preview', role.availability)
        self.assertEqual(role.authority, 'proposal_only')
        self.assertTrue(any('restricted preview' in limit for limit in role.hard_limits))

    def test_route_keeps_acadiar_as_authority(self):
        route = route_task('ship public release')
        self.assertEqual(route['authority'], 'acadiar')
        self.assertEqual(route['model_outputs_are'], 'proposals_only')
        self.assertIn('operator_gate_if_protected', route['required_before_execution'])


if __name__ == '__main__':
    unittest.main()
