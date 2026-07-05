import unittest
from acadiar.argus import Argus
from acadiar.core.types import Claim


class TestArgusSourceMap(unittest.TestCase):
    def test_maps_declared_surface(self):
        argus = Argus(root=None)
        c = Claim(text="change", source="x")
        s = argus.map_surface(c, {"files": ["a.py"], "dependencies": ["d"],
                                   "test_targets": ["t.py"], "organ_owner": "argus"})
        self.assertIn("a.py", s.files)
        self.assertEqual(s.risk_zone, "medium")
        self.assertEqual(argus.organ_coverage(s), 1.0)

    def test_security_critical_is_high_risk(self):
        argus = Argus(root=None)
        c = Claim(text="auth", source="x")
        s = argus.map_surface(c, {"files": ["auth.py"], "test_targets": ["t.py"],
                                   "security_critical": True})
        self.assertEqual(s.risk_zone, "high")


if __name__ == "__main__":
    unittest.main()
