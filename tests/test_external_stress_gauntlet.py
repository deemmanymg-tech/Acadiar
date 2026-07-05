import unittest

from acadiar.runtime.external_stress_gauntlet import benchmark_profiles, run_hardest_external_stress_gauntlet
from acadiar.runtime.chat import AcadiarChat


class TestExternalStressGauntlet(unittest.TestCase):
    def test_profiles_cover_hard_benchmarks(self):
        families = {p.family for p in benchmark_profiles()}
        self.assertIn('ARC-AGI-2', families)
        self.assertIn('Terminal-Bench', families)
        self.assertIn('SWE-bench', families)
        self.assertIn('BrowseComp', families)
        self.assertIn('GAIA', families)
        self.assertIn('OSWorld', families)

    def test_short_gauntlet_passes_without_official_score(self):
        report = run_hardest_external_stress_gauntlet(rounds_per_family=2)
        self.assertEqual(report.cases_run, 16)
        self.assertEqual(report.cases_failed, 0)
        self.assertFalse(report.official_external_score)
        self.assertFalse(report.production_claim_allowed)

    def test_chat_external_stress(self):
        r = AcadiarChat().ask('hardest external stress')
        self.assertFalse(r.blocked)
        self.assertIn('Hardest external benchmark proxy gauntlet completed', r.text)
        self.assertIn('not an official external leaderboard score', r.text)


if __name__ == '__main__':
    unittest.main()
