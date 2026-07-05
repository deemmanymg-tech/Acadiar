import os
import unittest

from acadiar.argus import scanner

_REPO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


class TestArgusScan(unittest.TestCase):
    def test_scans_real_tree(self):
        report = scanner.scan(_REPO_ROOT)
        self.assertGreater(report.files_scanned, 5)
        # Core organs must be discovered as real modules on disk.
        joined = "\n".join(report.modules)
        for expected in ("acadiar.aegis.gate", "acadiar.heart.claims",
                         "acadiar.runtime.control_plane", "acadiar.mnemos.store"):
            self.assertIn(expected, joined)
        self.assertTrue(report.test_targets)

    def test_no_stale_references(self):
        report = scanner.scan(_REPO_ROOT)
        self.assertEqual(report.stale_references, [],
                         msg=f"stale refs: {report.stale_references}")
        self.assertTrue(report.passed)


if __name__ == "__main__":
    unittest.main()
