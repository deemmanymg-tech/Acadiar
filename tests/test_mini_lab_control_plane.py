import json
import tempfile
import unittest
from pathlib import Path

from acadiar.mini_lab.control_plane import MiniLabController


class TestMiniLabControlPlane(unittest.TestCase):
    def test_go_no_go_writes_status_and_stays_no_go_without_external_proof(self):
        with tempfile.TemporaryDirectory() as tmp:
            status_file = Path(tmp) / 'mini_lab_status.json'
            report = MiniLabController(status_file).run_go_no_go(stress_runs=3, external_rounds_per_family=1)
            self.assertEqual(report.deployment_readiness, 'NO-GO')
            self.assertTrue(status_file.exists())
            data = json.loads(status_file.read_text())
            self.assertFalse(data['gates']['E11'])
            self.assertIn('E07', data['gates'])

    def test_e11_uses_e01_to_e10_not_self_referential_all_values(self):
        with tempfile.TemporaryDirectory() as tmp:
            c = MiniLabController(Path(tmp) / 'mini_lab_status.json')
            for i in range(1, 11):
                c.gates[f'E{i:02d}'] = True
            c._audit_customer_pilot_and_final_gate(True)
            self.assertTrue(c.gates['E11'])


if __name__ == '__main__':
    unittest.main()
