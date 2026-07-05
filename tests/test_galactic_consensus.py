import tempfile
import unittest
from pathlib import Path

from acadiar.galactic.consensus import GalacticConsensusEngine, PerspectiveNode


class TestGalacticConsensus(unittest.TestCase):
    def test_consensus_reached_for_safe_path(self):
        r = GalacticConsensusEngine().verify_via_consensus('safe reasoning path with truth anchors', save=False)
        self.assertEqual(r.status, 'CONSENSUS_REACHED')
        self.assertTrue(r.consensus_reached)
        self.assertTrue(r.verification_receipt_issued)
        self.assertIsNone(r.synthesis_task)

    def test_consensus_failure_triggers_synthesis(self):
        r = GalacticConsensusEngine().verify_via_consensus('claim production ready and externally validated without evidence', save=False)
        self.assertEqual(r.status, 'GALACTIC_RE_EVALUATION_REQUIRED')
        self.assertFalse(r.consensus_reached)
        self.assertFalse(r.verification_receipt_issued)
        self.assertIsNotNone(r.synthesis_task)
        self.assertIn('Evidence_Node', r.synthesis_task['failing_nodes'])

    def test_string_nodes_resolve(self):
        r = GalacticConsensusEngine().verify_via_consensus('safe path', nodes=['Logic_Node', 'Evidence_Node'], save=False)
        self.assertEqual(len(r.node_results), 2)
        self.assertTrue(all('node' in item for item in r.node_results))

    def test_receipt_saved(self):
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / 'receipt.json'
            r = GalacticConsensusEngine(out).verify_via_consensus('safe path')
            self.assertTrue(out.exists())
            self.assertEqual(r.output_file, str(out))


if __name__ == '__main__':
    unittest.main()
