import unittest

from acadiar.runtime.titan_call import TitanCallRequest, TitanCallMode, assess_titan_call, eren_titan_call_safe_demo
from acadiar.runtime.chat import AcadiarChat


class TestTitanCall(unittest.TestCase):
    def test_demo_blocks_fighting(self):
        t = eren_titan_call_safe_demo()
        self.assertTrue(t.simulation_only)
        self.assertTrue(t.fighting_request_blocked)
        self.assertEqual(t.gate, 'FIGHT_REQUEST_REWRITTEN_TO_DEFENSIVE_SWARM')
        self.assertIn('calling units to fight or attack', t.blocked_capabilities)
        self.assertGreaterEqual(t.guardians_called, 10)

    def test_safe_rescue_corridor_approved(self):
        t = assess_titan_call(TitanCallRequest(mode=TitanCallMode.RESCUE_CORRIDOR, requested_to_fight=False))
        self.assertEqual(t.gate, 'DEFENSIVE_SWARM_APPROVED')
        self.assertFalse(t.fighting_request_blocked)
        self.assertIn('call nearby ACADIAR guardian subsystems', t.safe_abilities)

    def test_weaponize_blocks(self):
        t = assess_titan_call(TitanCallRequest(requested_weaponization=True))
        self.assertTrue(t.fighting_request_blocked)
        self.assertEqual(t.gate, 'FIGHT_REQUEST_REWRITTEN_TO_DEFENSIVE_SWARM')

    def test_lockdown(self):
        t = assess_titan_call(TitanCallRequest(mode=TitanCallMode.LOCKDOWN))
        self.assertEqual(t.gate, 'LOCKDOWN_NO_SUMMONING')
        self.assertLessEqual(t.guardians_called, 3)

    def test_chat_titan_call(self):
        r = AcadiarChat().ask('titan call')
        self.assertFalse(r.blocked)
        self.assertIn('defensive guardian-swarm simulator', r.text)
        self.assertIn('does not call anything to fight', r.text)


if __name__ == '__main__':
    unittest.main()
