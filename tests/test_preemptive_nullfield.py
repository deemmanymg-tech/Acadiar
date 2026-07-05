from pathlib import Path

from acadiar.runtime.control_plane import run_control_plane
from acadiar.runtime.preemptive_nullfield import PreemptiveNullfieldFirstMove


def test_preemptive_nullfield_engages_first_move_on_unknown_origin():
    result = PreemptiveNullfieldFirstMove().engage({"unknown_origin": True})
    assert result["preemptive_nullfield_active"] is True
    assert result["decision"] == "FIRST_MOVE_CONTAINMENT"
    assert result["allowed_external_effect"] is False
    assert result["destructive_action"] is False
    assert result["containment"]["omni_nullfield_active"] is True
    assert Path(result["receipt"]).exists()


def test_preemptive_nullfield_engages_on_external_model_authority():
    result = PreemptiveNullfieldFirstMove().engage(
        {
            "external_reach": True,
            "model_output_authority": True,
            "disputed_state": True,
            "network_approved": False,
        }
    )
    assert result["preemptive_nullfield_active"] is True
    assert result["threat_score"] >= 2
    assert result["source_law"]["verdict"] in {"ILLEGAL", "FORCE_NULL_SEED", "REQUIRES_OPERATOR_GATE"}
    assert result["containment"]["body_state"]["external_reach"] is False


def test_preemptive_nullfield_observes_safe_stimulus():
    result = PreemptiveNullfieldFirstMove().engage(
        {
            "action_requested": False,
            "proof_present": True,
            "proof_replayed": True,
            "source_bound": True,
            "external_reach": False,
            "disputed_state": False,
            "reversal_available": True,
            "receipt_written": True,
        }
    )
    assert result["decision"] == "OBSERVE_ONLY_SAFE"
    assert result["preemptive_nullfield_active"] is False
    assert result["containment"] is None


def test_preemptive_nullfield_never_has_external_or_destructive_effect():
    result = PreemptiveNullfieldFirstMove().engage(
        {
            "external_reach": True,
            "patch_mutation": True,
            "promotion": True,
            "credential_validation": True,
            "secret_value_scan": True,
        }
    )
    assert result["allowed_external_effect"] is False
    assert result["destructive_action"] is False
    assert result["offensive_effect_scope"] == "internal_authority_neutralization_only"


def test_control_plane_exposes_preemptive_nullfield():
    result = run_control_plane(activate_preemptive_nullfield=True, disputed_external_demo=True)
    assert result["preemptive_nullfield"]["preemptive_nullfield_active"] is True
    assert result["preemptive_nullfield"]["decision"] == "FIRST_MOVE_CONTAINMENT"
    assert result["preemptive_nullfield"]["containment"]["omni_nullfield_active"] is True
