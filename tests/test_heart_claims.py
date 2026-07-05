import unittest
from acadiar.heart import Heart, CONFIDENCE_THRESHOLD
from acadiar.core.types import Claim, Evidence, ClaimStatus


class TestHeartClaims(unittest.TestCase):
    def setUp(self):
        self.heart = Heart()

    def test_no_evidence_no_source_stays_unverified(self):
        c = Claim(text="unbacked claim", source=None)
        self.heart.verify(c, [])
        self.assertEqual(c.status, ClaimStatus.UNVERIFIED.value)
        self.assertEqual(c.confidence, 0.0)

    def test_strong_evidence_verifies(self):
        c = Claim(text="backed", source="x.py")
        evs = [Evidence(c.id, "source", "x.py"), Evidence(c.id, "test", "t.py")]
        self.heart.verify(c, evs)
        self.assertEqual(c.status, ClaimStatus.VERIFIED.value)
        self.assertGreaterEqual(c.confidence, CONFIDENCE_THRESHOLD)

    def test_weak_evidence_supported_then_downgraded(self):
        c = Claim(text="weak", source="x.py")
        self.heart.verify(c, [Evidence(c.id, "assertion", "x.py")])
        self.assertEqual(c.status, ClaimStatus.SUPPORTED.value)
        self.heart.downgrade_unsupported(c)
        self.assertEqual(c.status, ClaimStatus.DOWNGRADED.value)


if __name__ == "__main__":
    unittest.main()
