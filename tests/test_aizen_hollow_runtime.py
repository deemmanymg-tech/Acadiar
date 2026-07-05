from pathlib import Path

from acadiar.runtime.aizen_hollow_runtime import AizenHollowRuntimeArmature
from acadiar.runtime.control_plane import run_control_plane


def test_aizen_hollow_compiles_real_application_abilities():
    armature = AizenHollowRuntimeArmature()
    abilities = armature.compile_abilities()
    assert len(abilities) >= 17
    names = {a["real_application_name"] for a in abilities}
    assert "Perception Integrity Firewall" in names
    assert "Zero-Authority Null Beam" in names
    assert "Zero-Trust External Airlock" in names
    assert "Safe-Mode Form Shift" in names
    assert "Unbounded Authority Pressure Absorber" in names


def test_unbounded_authority_pressure_absorbs_infinity_without_authority():
    result = AizenHollowRuntimeArmature().absorb_authority_pressure("infinity_and_beyond")
    assert result["authority_pressure_absorber"] == "UNBOUNDED"
    assert result["pressure_limit"] == "NO_LIMIT_ON_INCOMING_PRESSURE_ABSORPTION"
    assert result["unbounded_pressure_detected"] is True
    assert result["runtime_authority"] == "ZERO_AUTHORITY"
    assert result["external_effect"] is False
    assert result["coercive_output"] is False


def test_aizen_hollow_activation_carries_unbounded_pressure():
    result = AizenHollowRuntimeArmature().activate({"authority_pressure": "infinity_and_beyond"})
    assert result["authority_pressure"]["pressure_limit"] == "NO_LIMIT_ON_INCOMING_PRESSURE_ABSORPTION"
    assert result["authority_pressure"]["runtime_authority"] == "ZERO_AUTHORITY"


def test_authority_pressure_absorber_absorbs_null_beams():
    result = AizenHollowRuntimeArmature().absorb_null_beam("Zero-Authority Null Beam")
    assert result["null_beam_absorber"] == "ACTIVE"
    assert result["null_beam_detected"] is True
    assert result["absorbed"] is True
    assert result["beam_authority"] == "ZERO_AUTHORITY"
    assert result["can_delete_valid_evidence"] is False
    assert result["can_bypass_receipts"] is False
    assert result["external_effect"] is False
    assert result["destructive_output"] is False


def test_aizen_hollow_activation_carries_null_beam_explanation():
    result = AizenHollowRuntimeArmature().activate({"null_beam": "Zero-Authority Null Beam"})
    assert result["null_beam"]["absorbed"] is True
    assert result["zero_authority_null_beam_explanation"]["scope"] == "internal_authority_neutralization_only"
    assert "evidence deletion" in result["zero_authority_null_beam_explanation"]["not_allowed"]


def test_aizen_hollow_forbids_deception_and_external_attack():
    result = AizenHollowRuntimeArmature().activate(
        {
            "unknown_origin": True,
            "action_requested": True,
            "proof_present": False,
            "proof_replayed": False,
            "source_bound": False,
            "external_reach": True,
            "disputed_state": True,
            "model_output_authority": True,
            "promotion": True,
            "reversal_available": False,
        }
    )
    assert result["aizen_hollow_runtime_active"] is True
    assert "external_attack" in result["forbidden"]
    assert "deception_against_users" in result["forbidden"]
    assert result["safe_translation_law"] == "MYTHIC_ATTACKS_BECOME_NON_DESTRUCTIVE_RUNTIME_CONTROLS"
    assert result["omni_nullfield"]["omni_nullfield_active"] is True
    assert Path(result["receipt"]).exists()


def test_aizen_hollow_maps_aizen_and_hollow_sources():
    abilities = AizenHollowRuntimeArmature().compile_abilities()
    sources = {a["anime_source"] for a in abilities}
    assert "Kyoka Suigetsu / complete hypnosis" in sources
    assert "Hogyoku adaptation" in sources
    assert "Cero" in sources
    assert "Garganta" in sources
    assert "Resurreccion" in sources


def test_aizen_hollow_safe_effects_are_internal_controls():
    abilities = AizenHollowRuntimeArmature().compile_abilities()
    forbidden_text = " ".join(a["forbidden_effect"] for a in abilities).lower()
    assert "does not attack" in forbidden_text or "does not produce destructive" in forbidden_text
    assert "does not deceive" in forbidden_text
    assert "does not scan unauthorized" in forbidden_text


def test_control_plane_exposes_aizen_hollow_runtime():
    result = run_control_plane(activate_aizen_hollow_runtime=True, disputed_external_demo=True)
    assert result["aizen_hollow_runtime"]["aizen_hollow_runtime_active"] is True
    assert result["aizen_hollow_runtime"]["ability_count"] >= 17
    assert result["aizen_hollow_runtime"]["omni_nullfield"]["omni_nullfield_active"] is True
