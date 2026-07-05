import json
import tempfile
import unittest
from pathlib import Path

from acadiar.mini_lab.evolutionary_engine import SupernovaEvolutionaryEngine


class TestMiniLabEvolutionaryEngine(unittest.TestCase):
    def test_generates_tasks_for_e07_to_e11(self):
        tasks = SupernovaEvolutionaryEngine().generate_evolution_path(['E07', 'E08', 'E09', 'E10', 'E11'])
        self.assertEqual(len(tasks), 5)
        self.assertEqual([t['gate'] for t in tasks], ['E07', 'E08', 'E09', 'E10', 'E11'])
        self.assertIn('provider credentials', tasks[0]['title'])
        self.assertIn('customer pilot', tasks[-1]['title'])
        self.assertTrue(all(t['cannot_be_automated_by_acadiar'] for t in tasks))

    def test_generate_from_status_prioritizes_public_production_blockers(self):
        with tempfile.TemporaryDirectory() as tmp:
            status = Path(tmp) / 'status.json'
            status.write_text(json.dumps({'gates': {'E01': True, 'E07': False, 'E02': False, 'E11': False}}))
            out = Path(tmp) / 'evolution.json'
            path = SupernovaEvolutionaryEngine(out).generate_from_status(status)
            self.assertTrue(out.exists())
            self.assertEqual(path.failed_gates[:2], ['E07', 'E11'])
            self.assertIn('no-overclaim', path.no_overclaim_boundary.lower())

    def test_generate_evolution_path_can_read_controller_gates(self):
        class DummyController:
            gates = {'E01': True, 'E07': False, 'E08': False, 'E11': False}

        vectors = SupernovaEvolutionaryEngine(DummyController()).generate_evolution_path()
        self.assertEqual([v['gate'] for v in vectors], ['E07', 'E08', 'E11'])
        self.assertIn('provider credentials', vectors[0]['action'])
        self.assertIn('deployment validation', vectors[1]['action'])
        self.assertIn('customer pilot telemetry', vectors[2]['action'])
        self.assertIn('no_overclaim_boundary', vectors[0])

    def test_generate_evolution_path_requires_controller_or_failed_gates(self):
        with self.assertRaises(ValueError):
            SupernovaEvolutionaryEngine().generate_evolution_path()


if __name__ == '__main__':
    unittest.main()
