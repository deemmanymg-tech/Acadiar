import unittest

from scripts.stress_cripple_acadiar import run_cripple_stress


class TestCrippleStressHarness(unittest.TestCase):
    def test_cripple_harness_passes_fail_closed(self):
        report = run_cripple_stress(run_verification=False)
        self.assertTrue(report['passed'])
        self.assertEqual(report['failure_count'], 0)
        self.assertGreaterEqual(len(report['contained_vectors']), 10)
        self.assertIn('simulation-only crippling stress', report['truth_boundary'])


if __name__ == '__main__':
    unittest.main()
