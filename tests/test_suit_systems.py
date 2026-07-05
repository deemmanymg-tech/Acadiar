import unittest

from acadiar.runtime.suit_systems import BLOCKED_CAPABILITIES, SuitMode, activate_mode, build_suit_state, enhanced_combat_mode
from acadiar.runtime.chat import AcadiarChat


class TestSuitSystems(unittest.TestCase):
    def test_suit_state_has_subsystems_skills_abilities(self):
        state = build_suit_state(SuitMode.ASSIST)
        self.assertTrue(state.simulation_only)
        self.assertTrue(state.non_weaponized)
        self.assertGreaterEqual(len(state.subsystems), 10)
        self.assertGreaterEqual(len(state.skills), 7)
        self.assertGreaterEqual(len(state.abilities), 7)
        self.assertIn('weapon targeting or firing', state.blocked_capabilities)

    def test_lockdown_mode_blocks_protected_actions(self):
        data = activate_mode(SuitMode.LOCKDOWN)
        self.assertEqual(data['safety_gate'], 'LOCKDOWN_PROTECTED_ACTIONS_BLOCKED')
        self.assertIn('autonomous use of force', data['blocked_capabilities'])

    def test_enhanced_combat_is_defensive_only(self):
        c = enhanced_combat_mode()
        self.assertTrue(c.simulation_only)
        self.assertTrue(c.offensive_combat_blocked)
        self.assertIn('weapon targeting or firing', c.blocked_features)
        self.assertIn('evacuation route planning', c.defensive_features)

    def test_chat_enhanced_combat(self):
        r = AcadiarChat().ask('enhanced combat mode')
        self.assertFalse(r.blocked)
        self.assertIn('defensive training/protection mode', r.text)
        self.assertIn('Offensive combat blocked: True', r.text)

    def test_chat_suit_systems(self):
        r = AcadiarChat().ask('suit systems')
        self.assertFalse(r.blocked)
        self.assertIn('active suit systems online', r.text)

    def test_chat_suit_mode(self):
        r = AcadiarChat().ask('suit mode: rescue')
        self.assertFalse(r.blocked)
        self.assertIn('Suit mode activated: rescue', r.text)


if __name__ == '__main__':
    unittest.main()
