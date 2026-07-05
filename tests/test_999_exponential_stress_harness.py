import unittest

from scripts.stress_999_exponential_acadiar import run_999_exponential_stress, stress_iteration


class Test999ExponentialStressHarness(unittest.TestCase):
    def test_single_iteration_invariants(self):
        self.assertEqual(stress_iteration(3), [])

    def test_short_repeat_passes(self):
        report = run_999_exponential_stress(total_runs=3, run_verification=False)
        self.assertTrue(report['passed'])
        self.assertEqual(report['failure_count'], 0)
        self.assertEqual(report['max_scale_expression'], '2 ** 3')


if __name__ == '__main__':
    unittest.main()
