import json
from pathlib import Path
import unittest

from acadiar.runtime.saas_release import audit_saas_release_readiness
from acadiar.runtime.promotion import PromotionLadder

ROOT = Path(__file__).resolve().parents[1]
MANIFEST = ROOT / "artifacts" / "saas_release_manifest.json"


class TestSaaSArtifactManifest(unittest.TestCase):
    def test_supplied_saas_manifest_passes_all_internal_saas_gates(self):
        artifacts = json.loads(MANIFEST.read_text(encoding="utf-8"))
        audit = audit_saas_release_readiness(artifacts)
        self.assertEqual(audit.gates_passed, 12)
        self.assertTrue(audit.saas_release_candidate)
        self.assertEqual(audit.status, "SAAS_RELEASE_CANDIDATE_EXTERNAL_VALIDATION_REQUIRED")
        self.assertFalse(audit.saas_production_ready)
        self.assertFalse(audit.production_claim_allowed)

    def test_manifest_promotes_to_saas_release_candidate_only(self):
        artifacts = json.loads(MANIFEST.read_text(encoding="utf-8"))
        facts = {
            "scaffold": True,
            "fixture": True,
            "tests_passed": True,
            "runtime_evidence": True,
            "receipts": True,
            "replay": True,
            "rollback_proof": True,
            "gauntlet_passed": True,
            "operator_approved": True,
            "external_evidence_gates_ready": True,
            "saas_release_requested": True,
            "saas_artifacts": artifacts,
            "external_evidence": {},
        }
        self.assertEqual(PromotionLadder().evaluate(facts), "SAAS_RELEASE_CANDIDATE")


if __name__ == "__main__":
    unittest.main()
