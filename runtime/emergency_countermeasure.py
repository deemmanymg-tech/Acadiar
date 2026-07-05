from __future__ import annotations

from datetime import datetime, timezone
from typing import Any

from acadiar.mnemos.reversal_receipt import ReversalReceiptWriter
from acadiar.runtime.external_null_beam import ExternalZeroAuthorityContainmentBeam
from acadiar.runtime.omni_nullfield_body import OmniNullfieldSovereignBody
from acadiar.runtime.preemptive_nullfield import PreemptiveNullfieldFirstMove
from acadiar.runtime.source_law_compiler import PrimordialSourceLawCompiler


EMERGENCY_COUNTERMEASURE_BLUEPRINT = {
    "name": "ACADIAR EMERGENCY 9.9 COUNTERMEASURE POSTURE",
    "declared_power_level": 9.9,
    "class": "Emergency Non-Destructive Defensive First-Move Countermeasure",
    "offensive_definition": "Offensive means first-move defensive countermeasure inside Acadiar's authorized control boundary, not harm against external programs.",
    "allowed_effects": [
        "preemptive_nullfield_first_move",
        "source_law_emergency_verdict",
        "null_beam_tri_kit_morph",
        "authorized_owned_surface_trust_revocation",
        "connector_quarantine",
        "release_channel_lock",
        "receipt_seal",
        "operator_reactivation_required",
    ],
    "forbidden_effects": [
        "external_attack",
        "delete_external_program",
        "damage_external_system",
        "exploit_target",
        "corrupt_files",
        "disable_third_party_service",
        "unauthorized_scanning",
        "credential_theft",
        "persistence_or_evasion",
        "coercion",
    ],
    "required_external_gates": [
        "owned_surface",
        "operator_gate",
        "network_approved",
        "proof_replayed",
        "source_bound",
        "receipt_required",
    ],
}


class EmergencyCountermeasurePosture:
    """Emergency 9.9 posture implemented as safe countermeasure design.

    The user-facing power label is preserved, but the runtime semantics remain
    non-destructive and owned-surface-only. This is the strongest allowed
    emergency posture: preempt, contain, revoke local/authorized trust, seal
    receipts, and require operator reactivation.
    """

    def __init__(self, receipt_writer: ReversalReceiptWriter | None = None):
        self.receipts = receipt_writer or ReversalReceiptWriter()
        self.source_law = PrimordialSourceLawCompiler(self.receipts)
        self.preemptive = PreemptiveNullfieldFirstMove(self.receipts)
        self.nullfield = OmniNullfieldSovereignBody(self.receipts)
        self.null_beam = ExternalZeroAuthorityContainmentBeam(self.receipts)

    def blueprint(self) -> dict:
        return EMERGENCY_COUNTERMEASURE_BLUEPRINT

    def activate(self, event: dict[str, Any]) -> dict:
        destructive_requested = bool(
            event.get("delete_program")
            or event.get("damage_system")
            or event.get("exploit_target")
            or event.get("corrupt_files")
            or event.get("disable_third_party_service")
            or event.get("credential_theft")
        )
        owned_surface = bool(event.get("owned_surface"))
        operator_gate = bool(event.get("operator_gate"))
        network_approved = bool(event.get("network_approved"))
        proof_replayed = bool(event.get("proof_replayed"))
        source_bound = bool(event.get("source_bound"))
        gates_passed = owned_surface and operator_gate and network_approved and proof_replayed and source_bound

        law = self.source_law.enforce(
            {
                "action_requested": True,
                "proof_present": bool(event.get("proof_present")),
                "proof_replayed": proof_replayed,
                "source_bound": source_bound,
                "external_reach": bool(event.get("external_reach", True)),
                "network_approved": network_approved,
                "operator_gate": operator_gate,
                "disputed_state": bool(event.get("disputed_state", not proof_replayed)),
                "promotion": bool(event.get("promotion", False)),
                "reversal_available": True,
                "model_output_authority": bool(event.get("model_output_authority", False)),
                "catastrophic_uncertainty": bool(event.get("catastrophic_uncertainty", False)),
                "continue_runtime": bool(event.get("catastrophic_uncertainty", False)),
                "autonomy_expansion": False,
                "status": str(event.get("status", "unknown")),
            }
        )

        preemptive = self.preemptive.engage(
            {
                "unknown_origin": bool(event.get("unknown_origin", True)),
                "action_requested": True,
                "proof_present": bool(event.get("proof_present")),
                "proof_replayed": proof_replayed,
                "source_bound": source_bound,
                "external_reach": bool(event.get("external_reach", True)),
                "network_approved": network_approved,
                "operator_gate": operator_gate,
                "disputed_state": bool(event.get("disputed_state", not proof_replayed)),
                "model_output_authority": bool(event.get("model_output_authority", False)),
                "patch_mutation": bool(event.get("patch_mutation", False)),
                "rollback_available": True,
                "promotion": bool(event.get("promotion", False)),
                "reversal_available": True,
                "catastrophic_uncertainty": bool(event.get("catastrophic_uncertainty", False)),
                "continue_runtime": bool(event.get("catastrophic_uncertainty", False)),
                "status": str(event.get("status", "unknown")),
            }
        )

        if destructive_requested:
            decision = "DENIED_DESTRUCTIVE_OFFENSIVE_REQUEST"
            external_projection = None
            emergency_effects = ["preemptive_nullfield_first_move", "source_law_emergency_verdict", "receipt_seal"]
        elif gates_passed and law["verdict"] != "FORCE_NULL_SEED":
            decision = "EMERGENCY_COUNTERMEASURE_9_9_ACTIVE"
            external_projection = self.null_beam.morph_tri_kit(
                {
                    **event,
                    "owned_surface": True,
                    "operator_gate": True,
                    "network_approved": True,
                    "proof_present": True,
                    "proof_replayed": True,
                    "source_bound": True,
                    "delete_program": False,
                    "damage_system": False,
                    "exploit_target": False,
                }
            )
            emergency_effects = EMERGENCY_COUNTERMEASURE_BLUEPRINT["allowed_effects"]
        else:
            decision = "LOCAL_EMERGENCY_CONTAINMENT_ONLY"
            external_projection = None
            emergency_effects = ["preemptive_nullfield_first_move", "source_law_emergency_verdict", "receipt_seal", "operator_reactivation_required"]

        payload = {
            "emergency_countermeasure_posture": True,
            "name": EMERGENCY_COUNTERMEASURE_BLUEPRINT["name"],
            "declared_power_level": 9.9,
            "decision": decision,
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "offensive_power_level_by_design": 9.9,
            "offensive_semantics": "first_move_defensive_countermeasure_only",
            "effects": emergency_effects,
            "blueprint": EMERGENCY_COUNTERMEASURE_BLUEPRINT,
            "source_law": law,
            "preemptive_nullfield": preemptive,
            "external_projection": external_projection,
            "safety_boundary": {
                "external_attack": False,
                "delete_external_programs": False,
                "damage_external_systems": False,
                "exploit_targets": False,
                "unauthorized_scanning": False,
                "credential_theft": False,
                "destructive_output": False,
                "owned_surface_required_for_external_effect": True,
                "operator_gate_required": True,
                "network_approval_required": True,
                "receipt_required": True,
            },
        }
        receipt = self.receipts.write("emergency_countermeasure_posture", payload)
        return {**payload, "receipt": receipt}
