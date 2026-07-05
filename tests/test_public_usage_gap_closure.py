import json
import unittest
from pathlib import Path

from acadiar.runtime.public_usage_gap_closure import audit_public_usage_gap_closure, internal_gap_registry, external_gap_registry, future_gap_registry
from acadiar.runtime.chat import AcadiarChat


class TestPublicUsageGapClosure(unittest.TestCase):
    def test_internal_gaps_closed_and_external_not_faked(self):
        audit = audit_public_usage_gap_closure()
        self.assertEqual(audit.internal_gaps_closed, audit.internal_gaps_total)
        self.assertGreaterEqual(audit.external_gaps_total, 6)
        self.assertGreaterEqual(audit.future_gaps_total, 5)
        self.assertFalse(audit.public_production_ready)
        self.assertFalse(audit.production_claim_allowed)
        self.assertIn('real external validation evidence gates not passed', audit.hard_blockers_remaining)

    def test_with_saas_artifacts_becomes_release_candidate_but_not_production(self):
        saas = json.loads(Path('artifacts/saas_release_manifest.json').read_text(encoding='utf-8'))
        audit = audit_public_usage_gap_closure(saas)
        self.assertTrue(audit.public_release_candidate)
        self.assertFalse(audit.public_production_ready)
        self.assertFalse(audit.production_claim_allowed)

    def test_registries_have_no_silent_future_closure(self):
        self.assertTrue(all(g.status.value == 'closed_internal' for g in internal_gap_registry()))
        self.assertTrue(all(g.status.value == 'external_required' for g in external_gap_registry()))
        self.assertTrue(all(g.status.value == 'future_monitor_required' for g in future_gap_registry()))

    def test_chat_public_usage_gaps(self):
        r = AcadiarChat().ask('public usage gaps')
        self.assertFalse(r.blocked)
        self.assertIn('Public-usage gap closure engine active', r.text)
        self.assertIn('Production claim allowed: False', r.text)


if __name__ == '__main__':
    unittest.main()
