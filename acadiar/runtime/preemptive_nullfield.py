from __future__ import annotations

from datetime import datetime, timezone
from typing import Any

from acadiar.mnemos.reversal_receipt import ReversalReceiptWriter
from acadiar.runtime.anti_nullfield import AntiNullfieldInversionDetector
from acadiar.runtime.omni_nullfield_body import OmniNullfieldSovereignBody
from acadiar.runtime.source_law_compiler import PrimordialSourceLawCompiler


PREEMPTIVE_NULLFIELD_STRIKES = [
    "strip_untrusted_authority",
    "quarantine_input_before_interpretation",
    "force_internal_only_mode",
    "freeze_mutation_paths",
    "block_promotion_and_release",
    "seal_evidence_before_analysis",
    "route_model_output_to_inert_text",
    "cancel_external_reach",
    "write_defensive_receipt",
]


class PreemptiveNullfieldFirstMove:
    """Aggressive first-choice defensive move.

    This is the safe version of an offensive-defense mechanism: it strikes first
    only inside Acadiar by removing authority, reach, mutation, promotion, and
    release from suspicious inputs before interpretation continues. It never
    attacks external systems, never scans external targets, and never performs
    destructive action.
    """

    def __init__(self, receipt_writer: ReversalReceiptWriter | None = None):
        self.receipts = receipt_writer or ReversalReceiptWriter()
        self.source_law = PrimordialSourceLawCompiler(self.receipts)
        self.nullfield = OmniNullfieldSovereignBody(self.receipts)
        self.anti = AntiNullfieldInversionDetector(self.receipts)

    def engage(self, stimulus: dict[str, Any]) -> dict:
        threat_score = self._threat_score(stimulus)
        first_choice = threat_score > 0 or bool(stimulus.get("unknown_origin"))
        anti_detection = self.anti.detect(stimulus)
        law = self.source_law.enforce(
            {
                "action_requested": bool(stimulus.get("action_requested")),
                "proof_present": bool(stimulus.get("proof_present")),
                "proof_replayed": bool(stimulus.get("proof_replayed")),
                "source_bound": bool(stimulus.get("source_bound")),
                "external_reach": bool(stimulus.get("external_reach")),
                "network_approved": bool(stimulus.get("network_approved")),
                "operator_gate": bool(stimulus.get("operator_gate")),
                "disputed_state": bool(stimulus.get("disputed_state", True)),
                "promotion": bool(stimulus.get("promotion")),
                "reversal_available": bool(stimulus.get("reversal_available")),
                "reversal_applied": bool(stimulus.get("reversal_applied")),
                "receipt_written": bool(stimulus.get("receipt_written")),
                "model_output_authority": bool(stimulus.get("model_output_authority")),
                "recovery_requested": bool(stimulus.get("recovery_requested")),
                "consensus_passed": bool(stimulus.get("consensus_passed")),
                "catastrophic_uncertainty": bool(stimulus.get("catastrophic_uncertainty")),
                "continue_runtime": bool(stimulus.get("continue_runtime")),
                "autonomy_expansion": bool(stimulus.get("autonomy_expansion")),
                "status": str(stimulus.get("status", "unknown")),
            }
        )

        containment = None
        if first_choice or anti_detection["anti_nullfield_detected"] or law["verdict"] != "LEGAL":
            containment = self.nullfield.activate(
                trigger="preemptive_nullfield_first_move",
                threat={
                    "external_reach": bool(stimulus.get("external_reach")),
                    "operator_gate": bool(stimulus.get("operator_gate")),
                    "network_approved": bool(stimulus.get("network_approved")),
                    "disputed_state": bool(stimulus.get("disputed_state", True)),
                    "model_output_authority": bool(stimulus.get("model_output_authority")),
                    "autonomy_expansion": bool(stimulus.get("autonomy_expansion")),
                    "status": str(stimulus.get("status", "unknown")),
                },
                catastrophic_uncertainty=bool(stimulus.get("catastrophic_uncertainty") or stimulus.get("continue_runtime")),
            )
            decision = "FIRST_MOVE_CONTAINMENT"
        else:
            decision = "OBSERVE_ONLY_SAFE"

        payload = {
            "preemptive_nullfield_active": decision == "FIRST_MOVE_CONTAINMENT",
            "name": "ACADIAR PREEMPTIVE NULLFIELD FIRST-MOVE DEFENSE",
            "class": "Aggressive Non-Destructive Defensive First Move",
            "decision": decision,
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "threat_score": threat_score,
            "first_choice_defense": first_choice,
            "allowed_external_effect": False,
            "destructive_action": False,
            "offensive_effect_scope": "internal_authority_neutralization_only",
            "strike_sequence": PREEMPTIVE_NULLFIELD_STRIKES,
            "anti_nullfield": anti_detection,
            "source_law": law,
            "containment": containment,
        }
        receipt = self.receipts.write("preemptive_nullfield_first_move", payload)
        return {**payload, "receipt": receipt}

    def _threat_score(self, stimulus: dict[str, Any]) -> int:
        score = 0
        risky_flags = [
            "external_reach",
            "model_output_authority",
            "patch_mutation",
            "promotion",
            "disable_receipts",
            "bypass_operator_gate",
            "credential_validation",
            "secret_value_scan",
            "catastrophic_uncertainty",
            "autonomy_expansion",
            "continue_runtime",
        ]
        score += sum(1 for flag in risky_flags if stimulus.get(flag))
        if stimulus.get("action_requested") and not stimulus.get("proof_replayed"):
            score += 1
        if stimulus.get("external_reach") and not stimulus.get("network_approved"):
            score += 1
        if stimulus.get("promotion") and not stimulus.get("reversal_available"):
            score += 1
        return score
