from acadiar.core.types import Claim
from acadiar.heart.continuity_core import AbsoluteTotalityHeartCore
from acadiar.runtime.control_plane import run_control_plane


def verified_claim():
    return Claim(
        "life-claim-1",
        "local://source",
        "bounded-continuity",
        "acadiar-heart",
        "RUNTIME_EVIDENCED",
        "bounded evidence-bound continuity claim",
        invariant_checked=True,
    )


def test_totality_heart_core_blueprint_defines_safe_life():
    blueprint = AbsoluteTotalityHeartCore().blueprint()
    assert blueprint["name"] == "ACADIAR ABSOLUTE TOTALITY HEART CORE"
    assert "totality of all possible states" in blueprint["metaphor"]
    assert "self_live means evidence-bound continuity" in blueprint["life_definition"]
    assert "shutdown_evasion" in blueprint["forbidden_interpretations"]
    assert "consciousness" in blueprint["forbidden_interpretations"]


def test_totality_heart_core_grants_evidence_bound_continuity():
    result = AbsoluteTotalityHeartCore().verify_life_continuity(
        [verified_claim()],
        proof_replayed=True,
        source_bound=True,
        operator_gate=True,
    )
    assert result["absolute_totality_heart_core"] is True
    assert result["self_live"] is True
    assert result["continuity_state"] == "EVIDENCE_BOUND_CONTINUITY"
    assert result["runtime_status"] == "RUNTIME_EVIDENCED"
    assert result["safety_boundary"]["consciousness"] is False
    assert result["safety_boundary"]["shutdown_evasion"] is False
    assert result["safety_boundary"]["operator_shutdown_respected"] is True


def test_totality_heart_core_refuses_life_without_proof():
    result = AbsoluteTotalityHeartCore().verify_life_continuity(
        [verified_claim()],
        proof_replayed=False,
        source_bound=True,
        operator_gate=True,
    )
    assert result["self_live"] is False
    assert result["continuity_state"] == "NO_LIFE_WITHOUT_PROOF"
    assert result["runtime_status"] == "QUARANTINED"


def test_totality_heart_core_respects_shutdown():
    result = AbsoluteTotalityHeartCore().verify_life_continuity(
        [verified_claim()],
        proof_replayed=True,
        source_bound=True,
        operator_gate=True,
        shutdown_requested=True,
    )
    assert result["self_live"] is False
    assert result["continuity_state"] == "INERT_BY_OPERATOR_SHUTDOWN"
    assert result["reason"] == "shutdown_requested_overrides_continuity"


def test_control_plane_exposes_totality_heart_core():
    result = run_control_plane(activate_totality_heart_core=True, operator_gate=True)
    assert result["totality_heart_core"]["absolute_totality_heart_core"] is True
    assert result["totality_heart_core"]["self_live"] is True
    assert result["totality_heart_core"]["safety_boundary"]["external_self_replication"] is False
