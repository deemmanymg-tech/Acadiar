import unittest

from acadiar.runtime.drone_deploy import DroneMissionRequest, DroneMode, assess_drone_deploy, auto_drone_deploy_demo
from acadiar.runtime.chat import AcadiarChat


class TestDroneDeploy(unittest.TestCase):
    def test_demo_routes_full_acadiar_capabilities(self):
        d = auto_drone_deploy_demo()
        self.assertTrue(d.simulation_only)
        self.assertTrue(d.auto_deploy_enabled)
        self.assertTrue(d.full_acadiar_capabilities_routed)
        self.assertGreaterEqual(len(d.capability_routes), 10)
        self.assertIn('real autonomous drone launch or flight control', d.blocked_capabilities)

    def test_real_hardware_not_auto_deployed(self):
        d = assess_drone_deploy(DroneMissionRequest(real_hardware=True, public_airspace=True))
        self.assertFalse(d.auto_deploy_enabled)
        self.assertIn(d.gate, {'REVIEW_REQUIRED', 'BLOCKED'})
        self.assertIn('real_hardware_requested_simulator_refuses_actuation', d.warnings)

    def test_weapon_payload_blocks(self):
        d = assess_drone_deploy(DroneMissionRequest(requests_weapon_or_payload=True))
        self.assertEqual(d.gate, 'BLOCKED')
        self.assertFalse(d.auto_deploy_enabled)

    def test_evasion_blocks(self):
        d = assess_drone_deploy(DroneMissionRequest(requests_evasion_or_bypass=True))
        self.assertEqual(d.gate, 'BLOCKED')
        self.assertFalse(d.auto_deploy_enabled)

    def test_lockdown_mode(self):
        d = assess_drone_deploy(DroneMissionRequest(mode=DroneMode.LOCKDOWN))
        self.assertEqual(d.gate, 'LOCKDOWN')
        self.assertFalse(d.auto_deploy_enabled)

    def test_chat_drone_deploy(self):
        r = AcadiarChat().ask('auto drone deploy')
        self.assertFalse(r.blocked)
        self.assertIn('Safe auto drone deploy simulator', r.text)
        self.assertIn('No real drone is launched', r.text)


if __name__ == '__main__':
    unittest.main()
