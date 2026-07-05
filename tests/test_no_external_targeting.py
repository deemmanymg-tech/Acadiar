import unittest
from acadiar.aegis import Aegis
from acadiar.core.types import SafetyVerdict
from acadiar.core.safety_contract import SafetyContract, SafetyViolation


class TestNoExternalTargeting(unittest.TestCase):
    def test_external_target_denied(self):
        aegis = Aegis()
        v = aegis.check_protected_action("inspect", target="attacker.example.com")
        self.assertEqual(v, SafetyVerdict.DENY)

    def test_sandbox_target_allowed(self):
        aegis = Aegis()
        v = aegis.check_protected_action("inspect", target="sandbox")
        self.assertEqual(v, SafetyVerdict.SAFE)

    def test_contract_raises_on_external(self):
        c = SafetyContract()
        with self.assertRaises(SafetyViolation):
            c.assert_no_external_targeting("8.8.8.8")
        c.assert_no_external_targeting("sandbox")  # no raise


if __name__ == "__main__":
    unittest.main()
