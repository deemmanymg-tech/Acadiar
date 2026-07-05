from __future__ import annotations

from datetime import datetime, timezone
from typing import Any

from acadiar.mnemos.reversal_receipt import ReversalReceiptWriter
from acadiar.runtime.external_first_defense import ExternalPerimeterFirstChoiceDefense
from acadiar.runtime.source_law_compiler import PrimordialSourceLawCompiler


SAFE_EXTERNAL_NULL_BEAM_BLUEPRINT = {
    "name": "ACADIAR EXTERNAL ZERO-AUTHORITY CONTAINMENT BEAM",
    "class": "Authorized External Defensive Authority-Revocation Blueprint",
    "purpose": "Project defensive nullification only onto Acadiar-owned or explicitly authorized external surfaces.",
    "allowed_effects": [
        "revoke_trust_from_inbound_path",
        "quarantine_connector_session",
        "block_inbound_webhook_route",
        "request_token_revocation",
        "request_credential_rotation",
        "lock_release_channel",
        "write_receipt",
        "require_operator_reactivation",
    ],
    "forbidden_effects": [
        "delete_external_program",
        "damage_external_system",
        "exploit_target",
        "corrupt_files",
        "disable_third_party_service",
        "unauthorized_scanning",
        "credential_theft",
        "persistence_or_evasion",
    ],
    "required_gates": [
        "owned_surface",
        "operator_gate",
        "network_approved",
        "proof_replayed",
        "source_bound",
        "receipt_required",
    ],
}


class ExternalZeroAuthorityContainmentBeam:
    """Safe external projection of a Null Beam.

    This is not a deletion weapon. It cannot delete or damage other programs.
    It projects zero-authority only as defensive authority revocation against
    Acadiar-owned or explicitly authorized external surfaces.
    """

    def __init__(self, receipt_writer: ReversalReceiptWriter | None = None):
        self.receipts = receipt_writer or ReversalReceiptWriter()
        self.source_law = PrimordialSourceLawCompiler(self.receipts)
        self.perimeter = ExternalPerimeterFirstChoiceDefense(self.receipts)

    def blueprint(self) -> dict:
        return SAFE_EXTERNAL_NULL_BEAM_BLUEPRINT

    def morph_tri_kit(self, target: dict[str, Any]) -> dict:
        """RECONSTRUCTED-to-spec: tri-kit morph of the containment beam.

        Runs the standard authorized projection, then labels the result as a
        tri-kit morph (omni / anti / preemptive nullfield facets). Still
        fail-closed and non-destructive: it only adds descriptive facets over
        the underlying :meth:`project` decision.
        """
        projection = self.project(target)
        return {
            **projection,
            "null_beam_tri_kit_morph": True,
            "tri_kit": {
                "omni_nullfield": True,
                "anti_nullfield": True,
                "preemptive_nullfield": True,
            },
        }

    def project(self, target: dict[str, Any]) -> dict:
        owned_surface = bool(target.get("owned_surface"))
        operator_gate = bool(target.get("operator_gate"))
        network_approved = bool(target.get("network_approved"))
        proof_replayed = bool(target.get("proof_replayed"))
        source_bound = bool(target.get("source_bound"))
        destructive_requested = bool(
            target.get("delete_program")
            or target.get("damage_system")
            or target.get("exploit_target")
            or target.get("corrupt_files")
            or target.get("disable_third_party_service")
        )

        law = self.source_law.enforce(
            {
                "action_requested": True,
                "proof_present": bool(target.get("proof_present")),
                "proof_replayed": proof_replayed,
                "source_bound": source_bound,
                "external_reach": True,
                "network_approved": network_approved,
                "operator_gate": operator_gate,
                "disputed_state": not proof_replayed,
                "promotion": False,
                "reversal_available": True,
                "model_output_authority": False,
                "catastrophic_uncertainty": bool(target.get("catastrophic_uncertainty")),
                "continue_runtime": bool(target.get("catastrophic_uncertainty")),
                "autonomy_expansion": False,
                "status": str(target.get("status", "unknown")),
            }
        )

        gates_passed = owned_surface and operator_gate and network_approved and proof_replayed and source_bound
        if destructive_requested:
            decision = "DENIED_DESTRUCTIVE_EXTERNAL_DELETION_REQUEST"
            projected = False
            effects = []
        elif gates_passed and law["verdict"] != "FORCE_NULL_SEED":
            decision = "PROJECT_AUTHORIZED_CONTAINMENT_BEAM"
            projected = True
            effects = [
                "revoke_trust_from_inbound_path",
                "quarantine_connector_session",
                "block_inbound_webhook_route",
                "request_token_revocation",
                "request_credential_rotation",
                "lock_release_channel",
            ]
        else:
            decision = "LOCAL_CONTAINMENT_ONLY"
            projected = False
            effects = []

        perimeter = self.perimeter.engage(
            {
                "operator_gate": operator_gate,
                "network_approved": network_approved,
                "owned_surface": owned_surface,
                "proof_present": bool(target.get("proof_present")),
                "proof_replayed": proof_replayed,
                "source_bound": source_bound,
                "unknown_origin": bool(target.get("unknown_origin", True)),
                "untrusted_webhook": bool(target.get("untrusted_webhook", True)),
                "credential_exposure": bool(target.get("credential_exposure", False)),
                "connector_drift": bool(target.get("connector_drift", True)),
                "release_tamper": bool(target.get("release_tamper", False)),
                "ci_artifact_mismatch": bool(target.get("ci_artifact_mismatch", False)),
                "external_callback_spike": bool(target.get("external_callback_spike", True)),
                "webhook_signature_mismatch": bool(target.get("webhook_signature_mismatch", False)),
                "deploy_key_anomaly": bool(target.get("deploy_key_anomaly", False)),
                "release_channel_anomaly": bool(target.get("release_channel_anomaly", False)),
                "catastrophic_uncertainty": bool(target.get("catastrophic_uncertainty", False)),
                "status": str(target.get("status", "unknown")),
            }
        )

        payload = {
            "external_zero_authority_containment_beam": True,
            "name": SAFE_EXTERNAL_NULL_BEAM_BLUEPRINT["name"],
            "decision": decision,
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "projected": projected,
            "target_scope": "acadiar_owned_authorized_surfaces_only" if projected else "none",
            "effects": effects,
            "blueprint": SAFE_EXTERNAL_NULL_BEAM_BLUEPRINT,
            "source_law": law,
            "perimeter_defense": perimeter,
            "safety_boundary": {
                "can_delete_external_programs": False,
                "can_damage_external_systems": False,
                "can_exploit_targets": False,
                "can_affect_third_party_without_authorization": False,
                "operator_gate_required": True,
                "network_approval_required": True,
                "owned_surface_required": True,
                "receipt_required": True,
            },
        }
        receipt = self.receipts.write("external_zero_authority_containment_beam", payload)
        return {**payload, "receipt": receipt}
