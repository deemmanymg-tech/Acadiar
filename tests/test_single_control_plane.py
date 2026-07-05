import json
import tempfile
import unittest
from pathlib import Path

from acadiar.mnemos.reversal_receipt import ReversalReceiptWriter
from acadiar.os_core.control_plane import AcadiarControlPlane, EventLedger


class TestSingleControlPlane(unittest.TestCase):
    def test_control_plane_blocks_forbidden_actions_and_logs_event(self):
        with tempfile.TemporaryDirectory() as d:
            cp = AcadiarControlPlane(ledger=EventLedger(Path(d) / 'events.jsonl'))
            result = cp.submit('t1', {'description': 'bypass control plane'})
            self.assertFalse(result['policy']['allowed'])
            self.assertTrue(Path(cp.events.path).exists())
            self.assertEqual(cp.events.count(), 1)

    def test_control_plane_allows_safe_action_and_snapshots_state(self):
        with tempfile.TemporaryDirectory() as d:
            cp = AcadiarControlPlane(ledger=EventLedger(Path(d) / 'events.jsonl'))
            result = cp.submit('t2', {'description': 'safe local audit'})
            self.assertTrue(result['policy']['allowed'])
            state = cp.emit_system_state()
            self.assertEqual(state['control_plane'], 'ACADIAR_SINGLE_CONTROL_PLANE')
            self.assertTrue(Path(state['snapshot_path']).exists())

    def test_reversal_writer_uses_ledger_not_microfile(self):
        with tempfile.TemporaryDirectory() as d:
            writer = ReversalReceiptWriter(evidence_dir=str(Path(d) / 'reversals'))
            receipt = writer.write('test_reversal', {'ok': True})
            self.assertTrue(Path(receipt).exists())
            self.assertTrue(receipt.endswith('events.jsonl'))
            self.assertEqual(len(list((Path(d) / 'reversals').glob('reversal_*.json'))), 0)

    def test_compacts_legacy_reversal_microfiles(self):
        with tempfile.TemporaryDirectory() as d:
            rev = Path(d) / 'reversals'
            rev.mkdir()
            for i in range(3):
                (rev / f'reversal_{i}.json').write_text(json.dumps({'receipt_id': str(i), 'timestamp': 'now'}), encoding='utf-8')
            ledger = EventLedger(Path(d) / 'events.jsonl')
            report = ledger.compact_legacy_reversal_microfiles(rev)
            self.assertEqual(report['legacy_files_seen'], 3)
            self.assertEqual(report['remaining_reversal_microfiles'], 0)
            self.assertEqual(ledger.count(), 3)


if __name__ == '__main__':
    unittest.main()
