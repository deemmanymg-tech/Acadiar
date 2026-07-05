import unittest

from acadiar.heart.status import (
    PromotionError, PromotionState, can_promote_to_base_integrated, promote,
)


class TestPromotionGate(unittest.TestCase):
    def test_cannot_promote_without_operator_signature(self):
        allowed, blocking = can_promote_to_base_integrated(
            gate1_gauntlet_passed=True,
            gate2_boundary_contract_present=True,
            gate4_argus_scan_passed=True,
            operator_approval_signed=False,  # unsigned
        )
        self.assertFalse(allowed)
        self.assertTrue(any("operator approval" in b for b in blocking))

    def test_promote_raises_when_gated(self):
        with self.assertRaises(PromotionError):
            promote(
                PromotionState.PROMOTION_GATED,
                gate1_gauntlet_passed=True,
                gate2_boundary_contract_present=True,
                gate4_argus_scan_passed=True,
                operator_approval_signed=False,
            )

    def test_promote_succeeds_only_when_all_gates_true(self):
        state = promote(
            PromotionState.PROMOTION_GATED,
            gate1_gauntlet_passed=True,
            gate2_boundary_contract_present=True,
            gate4_argus_scan_passed=True,
            operator_approval_signed=True,
        )
        self.assertEqual(state, PromotionState.BASE_INTEGRATED)


if __name__ == "__main__":
    unittest.main()
