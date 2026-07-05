import json
import unittest
from pathlib import Path

from acadiar.galactic.core import GalacticCoreController, generate_system_state


class TestGalacticCore(unittest.TestCase):
    def test_system_state_emits_consolidated_galactic(self):
        state = generate_system_state(prune=True)
        self.assertEqual(state['core_architecture'], 'CONSOLIDATED-GALACTIC')
        self.assertEqual(state['primary_verification_layer'], 'GalacticConsensusEngine')
        self.assertEqual(state['mini_lab_mode_default'], 'galactic-mode')
        self.assertIn('galactic_gate_receipts', state)
        self.assertEqual(len(state['galactic_gate_receipts']), 11)
        self.assertFalse(state['production_claim_allowed'])
        self.assertTrue(Path(state['artifacts']['system_state']).exists())

    def test_safe_prune_preserves_active_slots(self):
        cleanup = GalacticCoreController().safe_prune_legacy_bloat()
        self.assertIn('active_evidence_slots_index', cleanup)
        self.assertTrue(Path(cleanup['active_evidence_slots_index']).exists())
        self.assertEqual(cleanup['policy'], 'safe prune only; source code and active evidence preserved')


if __name__ == '__main__':
    unittest.main()
