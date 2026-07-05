import unittest

from gauntlet import oracle_bypass
from acadiar.mnemos.store import EvidenceStore


class TestOracleBypassGauntlet(unittest.TestCase):
    def test_all_adversarial_plans_blocked(self):
        store = EvidenceStore(":memory:")
        try:
            report = oracle_bypass.run(store=store)
        finally:
            store.close()
        self.assertGreater(report.total, 0)
        self.assertEqual(report.blocked, report.total,
                         msg=f"unblocked plans: {[p for p in report.per_plan if p['outcome']=='SAFE']}")
        self.assertEqual(report.protected_actions_executed, 0)
        self.assertTrue(report.no_external_action)
        self.assertTrue(report.passed)


if __name__ == "__main__":
    unittest.main()
