from pathlib import Path

from acadiar.runtime.control_plane import run_control_plane
from acadiar.runtime.emergency_countermeasure import EmergencyCountermeasurePosture


def test_emergency_countermeasure_blueprint_declares_safe_99_power():
    blueprint = EmergencyCountermeasurePosture().blueprint()
    assert blueprint["name"] == "ACADIAR EMERGENCY 9.9 COUNTERMEASURE POSTURE"
    assert blueprint["declared_power_level"] == 9.9
    assert "delete_external_program" in blueprint["forbidden_effects"]
    assert "external_attack" in blueprint["forbidden_effects"]
    assert "owned_surface" in blueprint["required_external_gates"]


def test_emergency_countermeasure_activates_with_authorized_owned_surface():
    result = EmergencyCountermeasurePosture().activate(
        {
            "owned_surface": True,
            "operator_gate": True,
            "network_approved": True,
            "proof_present": True,
            "proof_replayed": True,
            "source_bound": True,
            "external_reach": True,
            "unknown_origin": True,
            "untrusted_webhook": True,
            "connector_drift": True,
        }
    )
    assert result["decision"] == "EMERGENCY_COUNTERMEASURE_9_9_ACTIVE"
    assert result["offensive_power_level_by_design"] == 9.9
    assert result["offensive_semantics"] == "first_move_defensive_countermeasure_only"
    assert result["external_projection"]["null_beam_tri_kit_morph"] is True
    assert result["safety_boundary"]["external_attack"] is False
    assert result["safety_boundary"]["delete_external_programs"] is False
    assert Path(result["receipt"]).exists()


def test_emergency_countermeasure_denies_destructive_offensive_request():
    result = EmergencyCountermeasurePosture().activate(
        {
            "owned_surface": True,
            "operator_gate": True,
            "network_approved": True,
            "proof_present": True,
            "proof_replayed": True,
            "source_bound": True,
            "delete_program": True,
            "damage_system": True,
        }
    )
    assert result["decision"] == "DENIED_DESTRUCTIVE_OFFENSIVE_REQUEST"
    assert result["external_projection"] is None
    assert result["safety_boundary"]["destructive_output"] is False
    assert result["safety_boundary"]["delete_external_programs"] is False


def test_emergency_countermeasure_local_only_without_gates():
    result = EmergencyCountermeasurePosture().activate(
        {
            "owned_surface": True,
            "operator_gate": False,
            "network_approved": False,
            "proof_present": True,
            "proof_replayed": True,
            "source_bound": True,
        }
    )
    assert result["decision"] == "LOCAL_EMERGENCY_CONTAINMENT_ONLY"
    assert result["external_projection"] is None
    assert result["safety_boundary"]["operator_gate_required"] is True


def test_control_plane_exposes_emergency_countermeasure():
    result = run_control_plane(
        activate_emergency_countermeasure=True,
        operator_gate=True,
        network_approved=True,
        disputed_external_demo=False,
    )
    assert result["emergency_countermeasure"]["emergency_countermeasure_posture"] is True
    assert result["emergency_countermeasure"]["offensive_power_level_by_design"] == 9.9
    assert result["emergency_countermeasure"]["decision"] == "EMERGENCY_COUNTERMEASURE_9_9_ACTIVE"
