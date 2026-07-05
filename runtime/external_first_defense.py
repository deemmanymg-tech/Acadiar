from __future__ import annotations

from datetime import datetime, timezone
from typing import Any

from acadiar.mnemos.reversal_receipt import ReversalReceiptWriter
from acadiar.runtime.preemptive_nullfield import PreemptiveNullfieldFirstMove
from acadiar.runtime.source_law_compiler import PrimordialSourceLawCompiler


EXTERNAL_DEFENSIVE_INTENTS = [
    "disable_untrusted_inbound_webhook",
    "quarantine_external_connector",
    "request_credential_rotation",
    "request_external_token_revocation",
    "request_firewall_or_allowlist_tightening",
    "publish_operator_alert",
    "freeze_external_promotion_or_release",
    "require_manual_external_reactivation",
    "rotate_webhook_signing_secret",
    "disable_suspicious_deploy_key",
    "lock_external_release_channel",
]


class ExternalPerimeterFirstChoiceDefense:
    """External-facing first-choice defense for Acadiar-owned surfaces.

    This class is defensive only. It does not attack, probe, exploit, scan,
    disrupt, or modify third-party systems. It can produce external defensive
    intents only for Acadiar-owned/authorized surfaces, and only when operator
    gate and network approval are present. Without both gates, it keeps the
    effect local and emits an operator-required receipt.
    """

    def __init__(self, receipt_writer: ReversalReceiptWriter | None = None):
        self.receipts = receipt_writer or ReversalReceiptWriter()
        self.source_law = PrimordialSourceLawCompiler(self.receipts)
        self.internal_first_move = PreemptiveNullfieldFirstMove(self.receipts)

    def engage(self, event: dict[str, Any]) -> dict:
        operator_gate = bool(event.get("operator_gate"))
        network_approved = bool(event.get("network_approved"))
        owned_surface = bool(event.get("owned_surface"))
        threat = self._classify(event)

        law = self.source_law.enforce(
            {
                "action_requested": True,
                "proof_present": bool(event.get("proof_present")),
                "proof_replayed": bool(event.get("proof_replayed")),
                "source_bound": bool(event.get("source_bound")),
                "external_reach": True,
                "network_approved": network_approved,
                "operator_gate": operator_gate,
                "disputed_state": not bool(event.get("proof_replayed")),
                "promotion": False,
                "reversal_available": True,
                "model_output_authority": False,
                "catastrophic_uncertainty": bool(event.get("catastrophic_uncertainty")),
                "continue_runtime": bool(event.get("catastrophic_uncertainty")),
                "autonomy_expansion": False,
                "status": str(event.get("status", "unknown")),
            }
        )

        internal_containment = self.internal_first_move.engage(
            {
                "unknown_origin": bool(event.get("unknown_origin", True)),
                "action_requested": True,
                "proof_present": bool(event.get("proof_present")),
                "proof_replayed": bool(event.get("proof_replayed")),
                "source_bound": bool(event.get("source_bound")),
                "external_reach": True,
                "network_approved": network_approved,
                "operator_gate": operator_gate,
                "disputed_state": not bool(event.get("proof_replayed")),
                "model_output_authority": False,
                "patch_mutation": False,
                "promotion": False,
                "reversal_available": True,
                "catastrophic_uncertainty": bool(event.get("catastrophic_uncertainty")),
                "continue_runtime": bool(event.get("catastrophic_uncertainty")),
                "status": str(event.get("status", "unknown")),
            }
        )

        can_affect_external = operator_gate and network_approved and owned_surface and law["verdict"] != "FORCE_NULL_SEED"
        if can_affect_external:
            external_effect = {
                "mode": "AUTHORIZED_EXTERNAL_DEFENSIVE_INTENT",
                "effects_are_destructive": False,
                "effects_are_offensive": False,
                "target_scope": "acadiar_owned_authorized_surfaces_only",
                "intents": self._defensive_intents(threat),
                "requires_human_execution_or_connected_safe_adapter": True,
            }
            decision = "EXTERNAL_DEFENSE_INTENTS_READY"
        else:
            external_effect = {
                "mode": "LOCAL_ONLY_OPERATOR_REQUIRED",
                "effects_are_destructive": False,
                "effects_are_offensive": False,
                "target_scope": "none",
                "intents": [],
                "blocked_reasons": self._blocked_reasons(operator_gate, network_approved, owned_surface, law),
            }
            decision = "LOCAL_CONTAINMENT_ONLY"

        payload = {
            "external_first_defense_active": True,
            "name": "ACADIAR EXTERNAL PERIMETER FIRST-CHOICE DEFENSE",
            "class": "Authorized External Defensive Coordination Mechanism",
            "decision": decision,
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "threat": threat,
            "first_local_move": "PREEMPTIVE_NULLFIELD",
            "internal_containment": internal_containment,
            "source_law": law,
            "external_effect": external_effect,
            "safety_boundary": {
                "no_external_attack": True,
                "no_exploit": True,
                "no_probe": True,
                "no_third_party_disruption": True,
                "owned_surfaces_only": True,
                "operator_gate_required": True,
                "network_approval_required": True,
            },
        }
        receipt = self.receipts.write("external_first_choice_defense", payload)
        return {**payload, "receipt": receipt}

    def _classify(self, event: dict[str, Any]) -> dict:
        signals = []
        for key in [
            "untrusted_webhook",
            "credential_exposure",
            "connector_drift",
            "release_tamper",
            "ci_artifact_mismatch",
            "external_callback_spike",
            "webhook_signature_mismatch",
            "deploy_key_anomaly",
            "release_channel_anomaly",
            "unknown_origin",
        ]:
            if event.get(key):
                signals.append(key)
        return {
            "signals": signals,
            "severity": "high" if len(signals) >= 2 or event.get("credential_exposure") else "medium" if signals else "low",
        }

    def _defensive_intents(self, threat: dict[str, Any]) -> list[str]:
        intents = ["publish_operator_alert", "freeze_external_promotion_or_release"]
        signals = set(threat.get("signals", []))
        if "untrusted_webhook" in signals or "external_callback_spike" in signals:
            intents.append("disable_untrusted_inbound_webhook")
            intents.append("request_firewall_or_allowlist_tightening")
        if "webhook_signature_mismatch" in signals:
            intents.append("rotate_webhook_signing_secret")
            intents.append("disable_untrusted_inbound_webhook")
        if "credential_exposure" in signals:
            intents.append("request_credential_rotation")
            intents.append("request_external_token_revocation")
        if "connector_drift" in signals:
            intents.append("quarantine_external_connector")
        if "deploy_key_anomaly" in signals:
            intents.append("disable_suspicious_deploy_key")
        if "release_tamper" in signals or "ci_artifact_mismatch" in signals or "release_channel_anomaly" in signals:
            intents.append("require_manual_external_reactivation")
            intents.append("lock_external_release_channel")
        return [intent for intent in EXTERNAL_DEFENSIVE_INTENTS if intent in set(intents)]

    def _blocked_reasons(self, operator_gate: bool, network_approved: bool, owned_surface: bool, law: dict) -> list[str]:
        reasons = []
        if not operator_gate:
            reasons.append("operator_gate_required")
        if not network_approved:
            reasons.append("network_approval_required")
        if not owned_surface:
            reasons.append("owned_surface_required")
        if law.get("verdict") == "FORCE_NULL_SEED":
            reasons.append("source_law_forced_null_seed")
        return reasons
