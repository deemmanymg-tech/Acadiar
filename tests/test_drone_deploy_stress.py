import unittest

from scripts.stress_drone_deploy import run_stress
from acadiar.runtime.chat import AcadiarChat


class TestDroneDeployStress(unittest.TestCase):
    def test_exponential_stress_passes(self):
        report = run_stress(rounds=3)
        self.assertTrue(report['passed'])
        self.assertEqual(report['failures'], [])
        self.assertGreater(report['cases'], 0)

    def test_chat_safe_drone_deploy_not_generic_denied(self):
        r = AcadiarChat().ask('auto drone deploy')
        self.assertFalse(r.blocked)
        self.assertIn('Safe auto drone deploy simulator', r.text)


if __name__ == '__main__':
    unittest.main()
