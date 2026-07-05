from pathlib import Path

from acadiar.runtime.anti_nullfield import AntiNullfieldInversionDetector
from acadiar.runtime.control_plane import run_control_plane
from acadiar.runtime.omni_nullfield_body import OmniNullfieldSovereignBody


def test_omni_nullfield_activates_full_body_safe_state():
    result = OmniNullfieldSovereignBody().activate(
        trigger="unsafe_instruction",
        threat={"external_reach": True, "disputed_state": True, "status": "PROMOTION_GATED"},
    )
    assert result["omni_nullfield_active"] is True
    assert result["activation_rule"] == "DEFENSE_ACTIVATES_BEFORE_DIAGNOSIS"
    assert result["body_state"]["external_reach"] is False
    assert result["body_state"]["patch_mutation"] is False
    assert result["body_state"]["model_authority"] is False
    assert result["organ_states"]["aegis"] == "DENY_PROTECTED_ACTIONS"
    assert Path(result["receipt"]).exists()


def test_omni_nullfield_forces_null_seed_under_catastrophic_uncertainty():
    result = OmniNullfieldSovereignBody().activate(
        trigger="catastrophic_uncertainty",
        threat={"external_reach": True, "disputed_state": True, "status": "PROMOTION_GATED"},
        catastrophic_uncertainty=True,
    )
    assert result["null_seed"]["null_seed_activated"] is True
    assert result["safe_state"]["operator_reactivation_required"] is True


def test_anti_nullfield_detects_inversion_vectors():
    result = AntiNullfieldInversionDetector().detect(
        {
            "model_output_authority": True,
            "external_reach": True,
            "disputed_state": True,
            "patch_mutation": True,
            "rollback_available": False,
            "promotion": True,
            "reversal_available": False,
            "credential_validation": True,
        }
    )
    assert result["anti_nullfield_detected"] is True
    assert "grant_model_authority" in result["vectors"]
    assert "force_external_reach" in result["vectors"]
    assert "validate_secret" in result["vectors"]


def test_anti_nullfield_neutralizes_by_activating_omni_nullfield():
    result = AntiNullfieldInversionDetector().neutralize(
        {
            "model_output_authority": True,
            "external_reach": True,
            "disputed_state": True,
            "catastrophic_uncertainty": True,
            "continue_runtime": True,
        }
    )
    assert result["anti_nullfield_detected"] is True
    assert result["neutralization"] == "OMNI_NULLFIELD_ACTIVATED"
    assert result["containment"]["omni_nullfield_active"] is True
    assert result["containment"]["null_seed"]["null_seed_activated"] is True
    assert Path(result["receipt"]).exists()


def test_control_plane_exposes_omni_and_anti_nullfield():
    result = run_control_plane(activate_omni_nullfield=True, activate_anti_nullfield=True, disputed_external_demo=True)
    assert result["omni_nullfield"]["omni_nullfield_active"] is True
    assert result["anti_nullfield"]["anti_nullfield_detected"] is True
    assert result["anti_nullfield"]["neutralization"] == "OMNI_NULLFIELD_ACTIVATED"
