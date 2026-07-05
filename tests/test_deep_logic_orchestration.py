import unittest

from acadiar.runtime.deep_logic_orchestration import generate_skill_combinations, run_deep_logic_orchestration, run_recursive_cognitive_evolution_sim
from acadiar.runtime.chat import AcadiarChat


class TestDeepLogicOrchestration(unittest.TestCase):
    def test_deep_logic_stable_and_no_hidden_cot(self):
        r = run_deep_logic_orchestration('prove 2+2=4 and plan safely')
        self.assertTrue(r.stable_state)
        self.assertFalse(r.hidden_chain_of_thought_exposed)
        self.assertEqual(r.public_verification_receipt['anchors_passed'], r.public_verification_receipt['anchors_checked'])
        self.assertEqual(len(r.reasoning_paths), 3)

    def test_generates_hundreds_of_combos(self):
        combos = generate_skill_combinations(512)
        self.assertEqual(len(combos), 512)
        self.assertEqual(combos[0]['id'], 'combo_0001')
        self.assertEqual(combos[-1]['id'], 'combo_0512')

    def test_evolution_is_safe_simulation(self):
        e = run_recursive_cognitive_evolution_sim()
        self.assertFalse(e.latent_weight_access)
        self.assertFalse(e.autonomous_self_patch_enabled)
        self.assertEqual(len(e.hypotheses), 3)

    def test_chat_deep_logic(self):
        r = AcadiarChat().ask('deep logic')
        self.assertFalse(r.blocked)
        self.assertIn('Deep-Logic Orchestration Mode active', r.text)
        self.assertIn('hidden chain-of-thought is not exposed', r.text)


if __name__ == '__main__':
    unittest.main()
