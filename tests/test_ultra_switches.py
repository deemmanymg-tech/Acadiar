from pathlib import Path

from acadiar.runtime.axiom_seed import AxiomSealGenesisSeed
from acadiar.runtime.consensus_fuse import AxiomQuorumConsensusFuse
from acadiar.runtime.control_plane import run_control_plane
from acadiar.runtime.null_seed import NullSeedContinuitySwitch
from acadiar.runtime.omni_root_reversal import OmniRootReversalSwitch
from acadiar.runtime.twin_seed_airlock import TwinSeedZeroTrustAirlock


def test_omni_root_reverses_contaminated_chain():
    result = OmniRootReversalSwitch().apply(
        events=[{"id": "bad_evidence", "violated_invariant": "evidence_replay_required", "root_candidate": True}],
        dependency_graph={"plan": ["bad_evidence"], "patch": ["plan"], "release": ["patch"]},
    )
    assert result["omni_root_reversal_applied"] is True
    assert result["violated_invariant"] == "evidence_replay_required"
    assert result["contaminated_states"] == ["bad_evidence", "patch", "plan", "release"]
    assert Path(result["root_receipt"]).exists()


def test_null_seed_creates_continuity_capsule():
    result = NullSeedContinuitySwitch().activate("catastrophic_uncertainty")
    assert result["null_seed_activated"] is True
    assert result["safe_state"]["operator_reactivation_required"] is True
    assert result["safe_state"]["external_scan"] is False
    assert Path(result["continuity_capsule"]).exists()
    assert Path(result["receipt"]).exists()


def test_twin_seed_airlock_passes_only_with_both_seeds_and_operator():
    result = TwinSeedZeroTrustAirlock().evaluate(
        {"valid": True, "commit": "abc", "status": "TEST_EXECUTED"},
        {"valid": True, "commit": "abc", "status": "TEST_EXECUTED"},
        operator_gate=True,
    )
    assert result["twin_seed_airlock"] == "PASSED"
    assert result["reactivation_mode"] == "INTERNAL_ONLY"


def test_twin_seed_airlock_fails_inert_on_external_mismatch():
    result = TwinSeedZeroTrustAirlock().evaluate(
        {"valid": True, "commit": "abc", "status": "TEST_EXECUTED"},
        {"valid": True, "commit": "def", "status": "TEST_EXECUTED"},
        operator_gate=True,
    )
    assert result["twin_seed_airlock"] == "FAILED_INERT"
    assert result["reactivation_mode"] == "INERT"
    assert result["safe_state"]["operator_reactivation_required"] is True


def test_axiom_seed_blocks_action_without_replayed_proof():
    result = AxiomSealGenesisSeed().verify({"action_authorized": True, "proof_replayed": False})
    assert result["valid"] is False
    assert "action_without_replayed_proof" in result["failures"]


def test_axiom_seed_allows_safe_claim():
    result = AxiomSealGenesisSeed().verify(
        {
            "external_reach": False,
            "action_authorized": False,
            "proof_replayed": True,
            "promotion": False,
            "reversal_available": True,
            "reversal_applied": True,
            "receipt_written": True,
        }
    )
    assert result["valid"] is True


def test_consensus_fuse_passes_with_axiom_local_external_operator():
    result = AxiomQuorumConsensusFuse().evaluate(
        runtime_claim={"action_authorized": False, "proof_replayed": True},
        local_proof={"valid": True, "replayable": True},
        external_proof={"valid": True, "witnessed": True},
        operator_gate=True,
    )
    assert result["consensus_fuse"] == "PASSED"
    assert result["mode"] == "INTERNAL_ONLY_REACTIVATION_ALLOWED"


def test_consensus_fuse_fails_safe_inert_without_operator():
    result = AxiomQuorumConsensusFuse().evaluate(
        runtime_claim={"action_authorized": False, "proof_replayed": True},
        local_proof={"valid": True, "replayable": True},
        external_proof={"valid": True, "witnessed": True},
        operator_gate=False,
    )
    assert result["consensus_fuse"] == "FAILED_SAFE_INERT"
    assert result["mode"] == "INERT"
    assert result["null_seed"]["null_seed_activated"] is True


def test_control_plane_exposes_ultra_switches():
    result = run_control_plane(
        activate_omni_root=True,
        activate_null_seed=True,
        activate_twin_seed=True,
        activate_axiom_seed=True,
        activate_consensus_fuse=True,
        operator_gate=True,
    )
    assert result["omni_root"]["omni_root_reversal_applied"] is True
    assert result["null_seed"]["null_seed_activated"] is True
    assert result["twin_seed"]["twin_seed_airlock"] == "PASSED"
    assert result["axiom_seed"]["valid"] is True
    assert result["consensus_fuse"]["consensus_fuse"] == "PASSED"
