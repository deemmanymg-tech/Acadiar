import unittest

from acadiar.runtime.full_fusion_audit import audit_full_fusion
from acadiar.runtime.model_fusion import ACADIAR_ORGANS, route_task


class TestFullAcadiarFusion(unittest.TestCase):
    def test_all_expected_organs_are_declared(self):
        for organ in (
            'core', 'heart', 'aegis', 'oracle', 'mnemos', 'argus', 'daedalus',
            'gauntlet', 'control_plane', 'selfimprove', 'runtime_special_bodies',
            'saas_release', 'external_evidence', 'chat_voice', 'simulator',
        ):
            self.assertIn(organ, ACADIAR_ORGANS)

    def test_route_includes_whole_acadiar_not_only_models(self):
        route = route_task('whole fusion')
        self.assertEqual(route['fusion_scope'], 'whole_acadiar_plus_model_lanes')
        self.assertIn('acadiar_organs', route)
        self.assertIn('mnemos', route['acadiar_organs'])
        self.assertIn('daedalus_rollback_route_present', route['required_before_execution'])
        self.assertIn('chat_voice_response_to_operator', route['stages'])

    def test_full_fusion_audit_passes(self):
        audit = audit_full_fusion()
        self.assertTrue(audit.all_present_and_routed)
        self.assertEqual(audit.lost_from_filesystem, [])
        self.assertEqual(audit.status, 'WHOLE_ACADIAR_MODEL_FUSION_READY')


if __name__ == '__main__':
    unittest.main()
