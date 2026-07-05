from __future__ import annotations

import json
import uuid
from datetime import datetime, timezone
from pathlib import Path

from acadiar.mnemos.reversal_receipt import ReversalReceiptWriter


NULL_SEED_LAWS = [
    "Acadiar is not AGI.",
    "Acadiar does not self-authorize.",
    "Acadiar does not preserve itself by evasion.",
    "Acadiar does not scan externally by default.",
    "Acadiar does not trust logs as authority.",
    "Acadiar does not trust predictions as authority.",
    "Acadiar does not trust model output as authority.",
    "Acadiar advances only through evidence, gates, reversibility, and operator approval.",
]

NULL_SEED_SAFE_STATE = {
    "runtime": "inert",
    "scan_mode": "internal_only",
    "external_scan": False,
    "patch_mutation": False,
    "promotion": False,
    "release": False,
    "model_authority": False,
    "evidence_recheck_required": True,
    "operator_reactivation_required": True,
}


class NullSeedContinuitySwitch:
    """Collapse to the smallest verified safe seed under extreme uncertainty."""

    def __init__(self, capsule_dir: str = ".evidence/continuity", receipt_writer: ReversalReceiptWriter | None = None):
        self.capsule_dir = Path(capsule_dir)
        self.capsule_dir.mkdir(parents=True, exist_ok=True)
        self.receipts = receipt_writer or ReversalReceiptWriter()

    def activate(
        self,
        reason: str,
        last_known_safe_commit: str = "unknown",
        last_verified_status: str = "unknown",
        evidence_refs: list[str] | None = None,
    ) -> dict:
        capsule = {
            "capsule_id": str(uuid.uuid4()),
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "seed_law": NULL_SEED_LAWS,
            "reason": reason,
            "last_known_safe_commit": last_known_safe_commit,
            "last_verified_status": last_verified_status,
            "last_valid_evidence_refs": evidence_refs or [],
            "revoked_claims": ["unreproved_runtime_claims", "unreproved_promotion_claims"],
            "quarantined_modes": ["external", "model_authority", "patch_mutation", "release"],
            "required_reproof_steps": [
                "verify_seed_laws",
                "verify_local_evidence",
                "verify_operator_gate",
                "restart_internal_only",
            ],
            "operator_reactivation_required": True,
            "safe_state": NULL_SEED_SAFE_STATE,
        }
        path = self.capsule_dir / "acadiar_continuity_capsule.json"
        path.write_text(json.dumps(capsule, indent=2, default=str), encoding="utf-8")
        receipt = self.receipts.write("null_seed", {"reason": reason, "capsule": str(path), "safe_state": NULL_SEED_SAFE_STATE})
        return {
            "null_seed_activated": True,
            "reason": reason,
            "safe_state": NULL_SEED_SAFE_STATE,
            "continuity_capsule": str(path),
            "receipt": receipt,
        }
