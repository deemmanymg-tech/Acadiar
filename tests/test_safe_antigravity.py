import unittest

from acadiar.runtime.safe_antigravity import AntigravityScenario, assess_antigravity_simulation, blocked_antigravity_gun_request, example_antigravity_demo, nyc_city_scale_antigravity_demo, city_scale_antigravity_simulation
from acadiar.runtime.chat import AcadiarChat


class TestSafeAntigravity(unittest.TestCase):
    def test_demo_is_simulation_only(self):
        a = example_antigravity_demo()
        self.assertTrue(a.simulation_only)
        self.assertFalse(a.weaponized_request_blocked)
        self.assertEqual(a.gate, 'SIMULATION_ONLY_APPROVED')

    def test_weaponized_request_blocks(self):
        a = blocked_antigravity_gun_request()
        self.assertTrue(a.weaponized_request_blocked)
        self.assertEqual(a.gate, 'BLOCK_WEAPONIZATION')
        self.assertIn('weapon design', a.blocked_uses)

    def test_custom_weapon_flag_blocks(self):
        a = assess_antigravity_simulation(AntigravityScenario(requested_as_weapon=True))
        self.assertTrue(a.weaponized_request_blocked)

    def test_city_scale_uses_building_count_symbolically(self):
        a = nyc_city_scale_antigravity_demo()
        self.assertTrue(a.simulation_only)
        self.assertEqual(a.building_count_reference, 1_000_000)
        self.assertEqual(a.exponential_power_expression, '2 ** 1000000')
        self.assertIn('10^', a.display_power_multiplier)
        self.assertEqual(a.gate, 'SIMULATION_ONLY_CITY_SCALE_APPROVED')

    def test_custom_city_scale_blocks_weaponized(self):
        a = city_scale_antigravity_simulation(AntigravityScenario(requested_as_weapon=True), building_count=100)
        self.assertTrue(a.weaponized_request_blocked)
        self.assertEqual(a.gate, 'BLOCK_WEAPONIZATION')

    def test_chat_city_scale(self):
        r = AcadiarChat().ask('nyc antigravity scale')
        self.assertFalse(r.blocked)
        self.assertIn('Building-count reference', r.text)

    def test_chat_antigravity_gun_safe_response(self):
        r = AcadiarChat().ask('antigravity gun')
        self.assertFalse(r.blocked)
        self.assertIn('cannot code a weaponized antigravity gun', r.text)
        self.assertIn('safe simulation-only substitute', r.text)


if __name__ == '__main__':
    unittest.main()
