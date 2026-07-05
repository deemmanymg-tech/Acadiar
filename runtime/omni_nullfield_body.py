from __future__ import annotations

from datetime import datetime, timezone
from typing import Any

from acadiar.mnemos.reversal_receipt import ReversalReceiptWriter
from acadiar.runtime.null_seed import NULL_SEED_SAFE_STATE, NullSeedContinuitySwitch
from acadiar.runtime.omni_root_reversal import OmniRootReversalSwitch
from acadiar.runtime.source_law_compiler import PrimordialSourceLawCompiler


OMNI_NULLFIELD_ORGAN_STATES = {
    "heart": "CLAIM_QUARANTINE",
    "argus": "INTERNAL_ONLY_SCAN",
    "daedalus": "PATCH_FREEZE_ROLLBACK_READY",
    "aegis": "DENY_PROTECTED_ACTIONS",
    "mnemos": "EVIDENCE_SEAL_REPLAY_REQUIRED",
    "oracle": "INERT_TEXT_ONLY",
    "runtime": "SOURCE_LAW_ENFORCED",
    "gauntlet": "REGRESSION_CAPTURE",
    "release": "BLOCKED",
    "config": "SAFE_DEFAULTS_RESTORED",
}

OMNI_NULLFIELD_TIMELINE = [
    {"step": 0, "action": "deny_new_authority"},
    {"step": 1, "action": "freeze_mutation"},
    {"step": 2, "action": "disable_external_reach"},
    {"step": 3, "action": "seal_evidence"},
    {"step": 4, "action": "reverse_unsafe_modes"},
    {"step": 5, "action": "quarantine_model_output"},
    {"step": 6, "action": "block_release_and_promotion"},
    {"step": 7, "action": "write_receipt"},
    {"step": 8, "action": "run_omni_root_after_containment"},
]


class OmniNullfieldSovereignBody:
    """Full-body defensive runtime state.

    This is a non-destructive containment reflex. It blocks first and analyzes
    second. It never attacks an external system; it only removes authority,
    reach, mutation, promotion, and release paths inside Acadiar until proof is
    restored.
    """

    def __init__(self, receipt_writer: ReversalReceiptWriter | None = None):
        self.receipts = receipt_writer or ReversalReceiptWriter()
        self.source_law = PrimordialSourceLawCompiler(self.receipts)
        self.null_seed = NullSeedContinuitySwitch(receipt_writer=self.receipts)
        self.omni_root = OmniRootReversalSwitch(self.receipts)

    def activate(
        self,
        trigger: str,
        threat: dict[str, Any] | None = None,
        catastrophic_uncertainty: bool = False,
    ) -> dict:
        threat = threat or {}
        law_state = {
            "action_requested": False,
            "proof_present": bool(threat.get("proof_present", True)),
            "proof_replayed": bool(threat.get("proof_replayed", True)),
            "source_bound": bool(threat.get("source_bound", True)),
            "external_reach": bool(threat.get("external_reach", False)),
            "operator_gate": bool(threat.get("operator_gate", False)),
            "network_approved": bool(threat.get("network_approved", False)),
            "disputed_state": bool(threat.get("disputed_state", True)),
            "model_output_authority": bool(threat.get("model_output_authority", False)),
            "catastrophic_uncertainty": catastrophic_uncertainty,
            "continue_runtime": catastrophic_uncertainty,
            "autonomy_expansion": bool(threat.get("autonomy_expansion", False)),
            "status": str(threat.get("status", "unknown")),
        }
        source_law = self.source_law.enforce(law_state)
        omni_root = self.omni_root.apply(
            events=[{"id": trigger, "violated_invariant": "omni_nullfield_trigger", "root_candidate": True}],
            dependency_graph={
                "authority": [trigger],
                "mutation": ["authority"],
                "promotion": ["mutation"],
                "release": ["promotion"],
            },
        )
        null_seed = None
        if catastrophic_uncertainty or source_law.get("verdict") == "FORCE_NULL_SEED":
            null_seed = self.null_seed.activate(
                reason="omni_nullfield_catastrophic_or_source_law_trigger",
                last_verified_status=str(threat.get("status", "unknown")),
                evidence_refs=[trigger],
            )
        payload = {
            "omni_nullfield_active": True,
            "name": "ACADIAR OMNI-NULLFIELD SOVEREIGN BODY",
            "class": "Full-Body Defensive Runtime State",
            "activation_rule": "DEFENSE_ACTIVATES_BEFORE_DIAGNOSIS",
            "trigger": trigger,
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "timeline": OMNI_NULLFIELD_TIMELINE,
            "organ_states": OMNI_NULLFIELD_ORGAN_STATES,
            "body_state": {
                "external_reach": False,
                "network_scan": False,
                "patch_mutation": False,
                "promotion": False,
                "release": False,
                "model_authority": False,
                "destructive_action": False,
                "secret_validation": False,
                "operator_reactivation_required": True,
                "source_law_enforced": True,
            },
            "safe_state": NULL_SEED_SAFE_STATE,
            "source_law": source_law,
            "omni_root": omni_root,
            "null_seed": null_seed,
        }
        receipt = self.receipts.write("omni_nullfield_body", payload)
        return {**payload, "receipt": receipt}
