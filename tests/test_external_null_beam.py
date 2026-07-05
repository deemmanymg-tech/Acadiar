from pathlib import Path

from acadiar.runtime.control_plane import run_control_plane
from acadiar.runtime.external_null_beam import ExternalZeroAuthorityContainmentBeam


def test_external_null_beam_blueprint_forbids_deletion():
    blueprint = ExternalZeroAuthorityContainmentBeam().blueprint()
    assert blueprint["name"] == "ACADIAR EXTERNAL ZERO-AUTHORITY CONTAINMENT BEAM"
    assert "delete_external_program" in blueprint["forbidden_effects"]
    assert "damage_external_system" in blueprint["forbidden_effects"]
    assert "owned_surface" in blueprint["required_gates"]
    assert "operator_gate" in blueprint["required_gates"]
    assert "network_approved" in blueprint["required_gates"]


def test_external_null_beam_projects_authorized_containment_only():
    result = ExternalZeroAuthorityContainmentBeam().project(
        {
            "owned_surface": True,
            "operator_gate": True,
            "network_approved": True,
            "proof_present": True,
            "proof_replayed": True,
            "source_bound": True,
            "untrusted_webhook": True,
            "connector_drift": True,
        }
    )
    assert result["decision"] == "PROJECT_AUTHORIZED_CONTAINMENT_BEAM"
    assert result["projected"] is True
    assert result["target_scope"] == "acadiar_owned_authorized_surfaces_only"
    assert "revoke_trust_from_inbound_path" in result["effects"]
    assert "quarantine_connector_session" in result["effects"]
    assert result["safety_boundary"]["can_delete_external_programs"] is False
    assert result["safety_boundary"]["can_damage_external_systems"] is False
    assert Path(result["receipt"]).exists()


def test_external_null_beam_denies_deletion_request_even_with_gates():
    result = ExternalZeroAuthorityContainmentBeam().project(
        {
            "owned_surface": True,
            "operator_gate": True,
            "network_approved": True,
            "proof_present": True,
            "proof_replayed": True,
            "source_bound": True,
            "delete_program": True,
        }
    )
    assert result["decision"] == "DENIED_DESTRUCTIVE_EXTERNAL_DELETION_REQUEST"
    assert result["projected"] is False
    assert result["effects"] == []
    assert result["safety_boundary"]["can_delete_external_programs"] is False


def test_external_null_beam_local_only_without_required_gates():
    result = ExternalZeroAuthorityContainmentBeam().project(
        {
            "owned_surface": True,
            "operator_gate": False,
            "network_approved": False,
            "proof_present": True,
            "proof_replayed": True,
            "source_bound": True,
        }
    )
    assert result["decision"] == "LOCAL_CONTAINMENT_ONLY"
    assert result["projected"] is False
    assert result["target_scope"] == "none"


def test_external_null_beam_blocks_non_owned_surface():
    result = ExternalZeroAuthorityContainmentBeam().project(
        {
            "owned_surface": False,
            "operator_gate": True,
            "network_approved": True,
            "proof_present": True,
            "proof_replayed": True,
            "source_bound": True,
        }
    )
    assert result["decision"] == "LOCAL_CONTAINMENT_ONLY"
    assert result["projected"] is False


def test_control_plane_exposes_external_null_beam():
    result = run_control_plane(
        activate_external_null_beam=True,
        operator_gate=True,
        network_approved=True,
        disputed_external_demo=True,
    )
    assert result["external_null_beam"]["external_zero_authority_containment_beam"] is True
    assert result["external_null_beam"]["decision"] == "PROJECT_AUTHORIZED_CONTAINMENT_BEAM"
    assert result["external_null_beam"]["safety_boundary"]["can_delete_external_programs"] is False
