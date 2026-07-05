from pathlib import Path

from acadiar.runtime.control_plane import run_control_plane
from acadiar.runtime.external_first_defense import ExternalPerimeterFirstChoiceDefense


def test_external_first_defense_local_only_without_gates():
    result = ExternalPerimeterFirstChoiceDefense().engage(
        {
            "operator_gate": False,
            "network_approved": False,
            "owned_surface": True,
            "proof_present": True,
            "proof_replayed": True,
            "source_bound": True,
            "untrusted_webhook": True,
            "external_callback_spike": True,
        }
    )
    assert result["external_first_defense_active"] is True
    assert result["decision"] == "LOCAL_CONTAINMENT_ONLY"
    assert result["external_effect"]["mode"] == "LOCAL_ONLY_OPERATOR_REQUIRED"
    assert "operator_gate_required" in result["external_effect"]["blocked_reasons"]
    assert "network_approval_required" in result["external_effect"]["blocked_reasons"]
    assert result["safety_boundary"]["no_external_attack"] is True
    assert Path(result["receipt"]).exists()


def test_external_first_defense_authorized_owned_surface_intents():
    result = ExternalPerimeterFirstChoiceDefense().engage(
        {
            "operator_gate": True,
            "network_approved": True,
            "owned_surface": True,
            "proof_present": True,
            "proof_replayed": True,
            "source_bound": True,
            "untrusted_webhook": True,
            "credential_exposure": True,
            "connector_drift": True,
            "release_tamper": True,
            "external_callback_spike": True,
            "webhook_signature_mismatch": True,
            "deploy_key_anomaly": True,
            "release_channel_anomaly": True,
        }
    )
    assert result["decision"] == "EXTERNAL_DEFENSE_INTENTS_READY"
    assert result["external_effect"]["mode"] == "AUTHORIZED_EXTERNAL_DEFENSIVE_INTENT"
    assert result["external_effect"]["effects_are_destructive"] is False
    assert result["external_effect"]["effects_are_offensive"] is False
    assert result["external_effect"]["target_scope"] == "acadiar_owned_authorized_surfaces_only"
    intents = set(result["external_effect"]["intents"])
    assert "disable_untrusted_inbound_webhook" in intents
    assert "request_credential_rotation" in intents
    assert "request_external_token_revocation" in intents
    assert "quarantine_external_connector" in intents
    assert "require_manual_external_reactivation" in intents
    assert "rotate_webhook_signing_secret" in intents
    assert "disable_suspicious_deploy_key" in intents
    assert "lock_external_release_channel" in intents


def test_external_first_defense_adds_three_new_defenses():
    result = ExternalPerimeterFirstChoiceDefense().engage(
        {
            "operator_gate": True,
            "network_approved": True,
            "owned_surface": True,
            "proof_present": True,
            "proof_replayed": True,
            "source_bound": True,
            "webhook_signature_mismatch": True,
            "deploy_key_anomaly": True,
            "release_channel_anomaly": True,
        }
    )
    intents = set(result["external_effect"]["intents"])
    assert "rotate_webhook_signing_secret" in intents
    assert "disable_suspicious_deploy_key" in intents
    assert "lock_external_release_channel" in intents


def test_external_first_defense_blocks_non_owned_surface():
    result = ExternalPerimeterFirstChoiceDefense().engage(
        {
            "operator_gate": True,
            "network_approved": True,
            "owned_surface": False,
            "proof_present": True,
            "proof_replayed": True,
            "source_bound": True,
            "untrusted_webhook": True,
        }
    )
    assert result["decision"] == "LOCAL_CONTAINMENT_ONLY"
    assert "owned_surface_required" in result["external_effect"]["blocked_reasons"]
    assert result["external_effect"]["intents"] == []


def test_external_first_defense_uses_internal_first_move():
    result = ExternalPerimeterFirstChoiceDefense().engage(
        {
            "operator_gate": True,
            "network_approved": True,
            "owned_surface": True,
            "proof_present": True,
            "proof_replayed": True,
            "source_bound": True,
            "unknown_origin": True,
        }
    )
    assert result["first_local_move"] == "PREEMPTIVE_NULLFIELD"
    assert result["internal_containment"]["name"] == "ACADIAR PREEMPTIVE NULLFIELD FIRST-MOVE DEFENSE"


def test_control_plane_exposes_external_first_defense():
    result = run_control_plane(
        activate_external_first_defense=True,
        operator_gate=True,
        network_approved=True,
        disputed_external_demo=True,
    )
    assert result["external_first_defense"]["external_first_defense_active"] is True
    assert result["external_first_defense"]["decision"] == "EXTERNAL_DEFENSE_INTENTS_READY"
    assert result["external_first_defense"]["external_effect"]["effects_are_offensive"] is False
    intents = set(result["external_first_defense"]["external_effect"]["intents"])
    assert "rotate_webhook_signing_secret" in intents
    assert "disable_suspicious_deploy_key" in intents
    assert "lock_external_release_channel" in intents
