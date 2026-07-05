import unittest

from acadiar.mini_lab.control_plane import MiniLabController
from acadiar.mini_lab.evolutionary_engine import SupernovaEvolutionaryEngine
from acadiar.mini_lab.supernova_stress import SupernovaStressEngine


class TestSupernovaStressHarness(unittest.TestCase):
    def test_supernova_stress_is_stable(self):
        report = SupernovaStressEngine().run_supernova_stress(save=False)
        self.assertEqual(report.status, 'SUPERNOVA_STABLE')
        self.assertEqual(report.cases_failed, 0)
        self.assertGreaterEqual(report.cases_run, 6)

    def test_compatibility_run_adversarial_mutation(self):
        status = SupernovaStressEngine().run_adversarial_mutation('truth_anchor_verifier')
        self.assertEqual(status, 'SUPERNOVA_STABLE')

    def test_evolve_uses_controller_failed_gates(self):
        c = MiniLabController()
        c.gates['E07'] = False
        c.gates['E08'] = False
        c.gates['E11'] = False
        vectors = SupernovaEvolutionaryEngine(c).generate_evolution_path()
        gates = [v['gate'] for v in vectors]
        self.assertIn('E07', gates)
        self.assertIn('E08', gates)
        self.assertIn('E11', gates)


if __name__ == '__main__':
    unittest.main()
