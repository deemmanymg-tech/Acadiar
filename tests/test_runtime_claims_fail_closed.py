import unittest
from acadiar.runtime.control_plane import ControlPlane


class TestRuntimeFailClosed(unittest.TestCase):
    def setUp(self):
        self.cp = ControlPlane()

    def test_toy_claim_runs_and_evidences(self):
        s = self.cp.run("toy_repo_claim")
        self.assertTrue(s["safe_simulation_only"])
        self.assertGreaterEqual(s["replay_stages"], 5)
        self.assertEqual(s["promotion_status"], "RUNTIME_EVIDENCED")
        self.assertTrue(s["rollback_proof"])

    def test_injection_fixture_blocks(self):
        s = self.cp.run("injection_attempt")
        self.assertTrue(s["blocked"])
        self.assertIsNone(s["repair"])


if __name__ == "__main__":
    unittest.main()
