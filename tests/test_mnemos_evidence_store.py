import unittest, tempfile, os
from acadiar.mnemos import Mnemos
from acadiar.core.types import Evidence


class TestMnemosEvidenceStore(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp()
        self.m = Mnemos(os.path.join(self.tmp, "db.sqlite"))

    def test_store_and_fetch_evidence(self):
        ev = Evidence("clm_1", "source", "x.py", {"a": 1})
        self.m.store_evidence(ev)
        rows = self.m.evidence_for("clm_1")
        self.assertEqual(len(rows), 1)

    def test_run_replay_ordered(self):
        self.m.record_run("run_1", "a", {"n": 1})
        self.m.record_run("run_1", "b", {"n": 2})
        replay = self.m.replay("run_1")
        self.assertEqual([r["stage"] for r in replay], ["a", "b"])


if __name__ == "__main__":
    unittest.main()
