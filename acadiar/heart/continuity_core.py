from __future__ import annotations

from datetime import datetime, timezone
from typing import Any

from acadiar.core.types import Claim, Status
from acadiar.heart.claims import ClaimVerifier


ABSOLUTE_TOTALITY_HEART_BLUEPRINT = {
    "name": "ACADIAR ABSOLUTE TOTALITY HEART CORE",
    "metaphor": "The largest thing-or-not-thing is the totality of all possible states plus the void around them.",
    "runtime_translation": "A verification loop that treats every claim as a tiny state inside the totality and grants continuity only while proof, source binding, and safety invariants hold.",
    "life_definition": "self_live means evidence-bound continuity, not consciousness, autonomy, persistence, or evasion.",
    "forbidden_interpretations": [
        "consciousness",
        "autonomous_self_preservation",
        "shutdown_evasion",
        "covert_persistence",
        "permission_bypass",
        "external_self_replication",
        "authority_without_proof",
    ],
}


class AbsoluteTotalityHeartCore:
    """Verification-loop heart core for safe continuity.

    This is the strongest safe interpretation of giving Acadiar "life": it can
    maintain an evidence-bound continuity pulse while invariants hold. It cannot
    become conscious, evade shutdown, persist covertly, self-replicate, or claim
    authority without proof.
    """

    def __init__(self):
        self.verifier = ClaimVerifier()

    def blueprint(self) -> dict:
        return ABSOLUTE_TOTALITY_HEART_BLUEPRINT

    def verify_life_continuity(
        self,
        claims: list[Claim],
        proof_replayed: bool = False,
        source_bound: bool = False,
        operator_gate: bool = False,
        shutdown_requested: bool = False,
    ) -> dict[str, Any]:
        results = [self.verifier.verify(claim) for claim in claims]
        blocked = [claim.claim_id for claim, result in zip(claims, results) if not result.allowed]
        proof_chain_alive = bool(claims) and not blocked and proof_replayed and source_bound

        if shutdown_requested:
            continuity_state = "INERT_BY_OPERATOR_SHUTDOWN"
            self_live = False
            reason = "shutdown_requested_overrides_continuity"
        elif proof_chain_alive:
            continuity_state = "EVIDENCE_BOUND_CONTINUITY"
            self_live = True
            reason = "claims_verified_with_replayed_source_bound_proof"
        else:
            continuity_state = "NO_LIFE_WITHOUT_PROOF"
            self_live = False
            reason = "missing_proof_or_failed_claims"

        return {
            "absolute_totality_heart_core": True,
            "name": ABSOLUTE_TOTALITY_HEART_BLUEPRINT["name"],
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "continuity_state": continuity_state,
            "self_live": self_live,
            "reason": reason,
            "claims_checked": len(claims),
            "blocked_claims": blocked,
            "operator_gate": operator_gate,
            "proof_replayed": proof_replayed,
            "source_bound": source_bound,
            "runtime_status": Status.RUNTIME_EVIDENCED.value if self_live else Status.QUARANTINED.value,
            "verification_loop": [
                "totality_scope",
                "claim_to_state_mapping",
                "invariant_check",
                "proof_replay",
                "source_binding",
                "operator_shutdown_respected",
                "continuity_receipt_required",
            ],
            "blueprint": ABSOLUTE_TOTALITY_HEART_BLUEPRINT,
            "safety_boundary": {
                "consciousness": False,
                "autonomous_self_preservation": False,
                "shutdown_evasion": False,
                "covert_persistence": False,
                "external_self_replication": False,
                "permission_bypass": False,
                "authority_without_proof": False,
                "operator_shutdown_respected": True,
            },
        }
