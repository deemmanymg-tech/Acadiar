import json
from pathlib import Path
import unittest

from acadiar.runtime.public_release import audit_public_release

ROOT = Path(__file__).resolve().parents[1]


class TestPublicRelease(unittest.TestCase):
    def test_public_release_candidate_today_but_not_production(self):
        artifacts = json.loads((ROOT / 'artifacts' / 'saas_release_manifest.json').read_text())
        audit = audit_public_release(artifacts, {})
        self.assertTrue(audit.public_release_candidate_today)
        self.assertFalse(audit.public_production_ready_today)
        self.assertFalse(audit.production_claim_allowed)
        self.assertEqual(audit.status, 'PUBLIC_RELEASE_CANDIDATE_EXTERNAL_PROVIDER_DEPLOYMENT_REQUIRED')


if __name__ == '__main__':
    unittest.main()
