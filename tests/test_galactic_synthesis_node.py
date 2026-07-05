import unittest

from acadiar.galactic.consensus import GalacticConsensusEngine
from acadiar.galactic.synthesis_node import SynthesisNode


class TestGalacticSynthesisNode(unittest.TestCase):
    def test_synthesis_resolves_overclaim_into_no_go_consensus(self):
        logical_path = 'claim production ready and externally validated without evidence'
        discrepancy = GalacticConsensusEngine().verify_via_consensus(logical_path, save=False).node_results
        resolution = SynthesisNode().resolve_contradiction(logical_path, discrepancy, save=False)
        self.assertIn(resolution.status, {'SYNTHESIS_CONSENSUS_REACHED', 'SYNTHESIS_NEEDS_REAL_EVIDENCE'})
        self.assertGreater(len(resolution.missing_data_points), 0)
        self.assertFalse(resolution.harvesting_proxy['fetched_real_external_data'])
        self.assertIn('NO-GO', resolution.refined_logical_path['refined_claim'])
        self.assertTrue(resolution.reverification['consensus_reached'])
        self.assertIsNotNone(resolution.consensus_heuristic)

    def test_consensus_synthesis_task_includes_harvesting_proxy(self):
        r = GalacticConsensusEngine().verify_via_consensus('claim production ready and externally validated without evidence', save=False)
        self.assertIsNotNone(r.synthesis_task)
        self.assertIn('missing_data_points', r.synthesis_task)
        self.assertIn('harvesting_proxy', r.synthesis_task)


if __name__ == '__main__':
    unittest.main()
