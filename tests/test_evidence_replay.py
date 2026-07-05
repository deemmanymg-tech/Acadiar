import unittest
from acadiar.runtime.control_plane import ControlPlane


class TestEvidenceReplay(unittest.TestCase):
    def test_run_is_fully_replayable(self):
        cp = ControlPlane()
        summary = cp.run("toy_repo_claim")
        replay = cp.mnemos.replay(summary["run_id"])
        stages = [r["stage"] for r in replay]
        for required in ["argus_surface", "receipt", "heartbeat"]:
            self.assertIn(required, stages)

    def test_run_count_increments(self):
        cp = ControlPlane()
        before = cp.mnemos.run_count()
        cp.run("toy_repo_claim")
        self.assertGreater(cp.mnemos.run_count(), before)


if __name__ == "__main__":
    unittest.main()
