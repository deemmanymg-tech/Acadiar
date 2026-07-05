import unittest
from acadiar.daedalus import Daedalus
from acadiar.core.types import Claim, AffectedSurface
from acadiar.core.safety_contract import SafetyViolation


class TestDaedalusRepairReceipt(unittest.TestCase):
    def setUp(self):
        self.d = Daedalus()
        self.claim = Claim(text="fix", source="x")

    def test_repair_has_rollback_and_test_target(self):
        surface = AffectedSurface(claim_id=self.claim.id, files=["a.py"],
                                   test_targets=["t.py"])
        plan = self.d.plan_repair(self.claim, surface)
        self.assertTrue(plan.rollback.reversible)
        self.assertTrue(plan.rollback.steps)
        self.assertEqual(plan.test_target, "t.py")

    def test_no_test_target_blocks_repair(self):
        surface = AffectedSurface(claim_id=self.claim.id, files=["a.py"], test_targets=[])
        with self.assertRaises(SafetyViolation):
            self.d.plan_repair(self.claim, surface)

    def test_receipt_written(self):
        r = self.d.write_receipt("run_1", "stage", {"k": "v"})
        self.assertEqual(r.run_id, "run_1")
        self.assertEqual(r.payload["k"], "v")


if __name__ == "__main__":
    unittest.main()
