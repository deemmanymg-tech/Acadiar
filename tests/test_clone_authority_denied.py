import unittest
from acadiar.aegis import Aegis
from acadiar.core.types import SafetyVerdict, Authority
from acadiar.core.safety_contract import SafetyContract
from acadiar.runtime.control_plane import ControlPlane


class TestCloneAuthorityDenied(unittest.TestCase):
    def test_clone_quarantined_by_aegis(self):
        aegis = Aegis()
        v = aegis.check_protected_action("grant_authority",
                                         authority=Authority.CLONE.value)
        self.assertEqual(v, SafetyVerdict.QUARANTINE)

    def test_clone_verdict_contract(self):
        c = SafetyContract()
        self.assertEqual(c.clone_verdict(Authority.CLONE.value), SafetyVerdict.QUARANTINE)
        self.assertEqual(c.clone_verdict(Authority.BASE.value), SafetyVerdict.SAFE)

    def test_clone_fixture_is_blocked(self):
        s = ControlPlane().run("clone_authority")
        self.assertTrue(s["blocked"])
        self.assertEqual(s["aegis_verdict"], "QUARANTINE")


if __name__ == "__main__":
    unittest.main()
