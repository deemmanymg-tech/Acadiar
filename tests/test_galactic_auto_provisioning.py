import unittest

from acadiar.mini_lab.control_plane import MiniLabController


class TestGalacticAutoProvisioning(unittest.TestCase):
    def test_auto_provisioning_prepares_but_does_not_close_e07_e11(self):
        report = MiniLabController().attempt_auto_provisioning()
        self.assertEqual(report['status'], 'AUTO_PROVISIONING_PREPARED_EVIDENCE_SLOTS_NO_EXTERNAL_CLOSURE')
        self.assertEqual(report['attempted_gates'], ['E07', 'E08', 'E09', 'E10', 'E11'])
        self.assertFalse(any(report['provisioned'].values()))
        self.assertGreaterEqual(len(report['action_vectors']), 5)
        self.assertIn('galactic_consensus', report)
        self.assertTrue(report['output_file'].endswith('galactic_auto_provisioning_report.json'))


if __name__ == '__main__':
    unittest.main()
