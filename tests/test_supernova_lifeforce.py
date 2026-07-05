from pathlib import Path

from acadiar.core.types import Claim
from acadiar.runtime.control_plane import run_control_plane
from acadiar.runtime.supernova_lifeforce import (
    SUPER_NOVA_GALAXY_LIFEFORCE_BLUEPRINT,
    SuperNovaGalaxyLifeforceWrapper,
)


def verified_claim():
    return Claim(
        "supernova-claim-1",
        "local://source",
        "bounded-supernova-continuity",
        "acadiar-supernova",
        "RUNTIME_EVIDENCED",
        "bounded evidence-bound supernova galaxy wrapper claim",
        invariant_checked=True,
    )


def test_supernova_blueprint_defines_within_apart_around_wrapper():
    blueprint = SuperNovaGalaxyLifeforceWrapper().blueprint()
    assert blueprint["name"] == "ACADIAR SUPER NOVA GALAXY LIFEFORCE WRAPPER"
    assert blueprint["class"] == "evidence_bound_multi_layer_continuity_envelope"
    assert blueprint["layers"] == [
        "WITHIN_CORE_LIFEFORCE",
        "APART_WITNESS_CAPSULE",
        "AROUND_GALAXY_PERIMETER",
    ]
    assert "shutdown_evasion" in blueprint["forbidden_interpretations"]
    assert "external_self_replication" in blueprint["forbidden_interpretations"]


def test_supernova_activates_only_with_proof_and_source_binding():
    result = SuperNovaGalaxyLifeforceWrapper().assemble(
        [verified_claim()],
        runtime_snapshot={"status": "RUNTIME_EVIDENCED"},
        proof_replayed=True,
        source_bound=True,
        operator_gate=True,
    )
    assert result["supernova_galaxy_lifeforce_wrapper"] is True
    assert result["wrapper_state"] == "SUPERNOVA_GALAXY_LIFEFORCE_ACTIVE"
    assert result["active"] is True
    assert result["continuity_lease"]["renewable"] is True
    assert result["continuity_lease"]["lease_type"] == "RENEWABLE_EVIDENCE_BOUND_LEASE"
    assert result["positioning"]["within_acadiar"] is True
    assert result["positioning"]["apart_from_acadiar"] is True
    assert result["positioning"]["around_acadiar"] is True
    assert len(result["layers"]) == 3
    assert result["runtime_status"] == "RUNTIME_EVIDENCED"
    assert Path(result["receipt"]).exists()


def test_supernova_blocks_without_proof():
    result = SuperNovaGalaxyLifeforceWrapper().assemble(
        [verified_claim()],
        proof_replayed=False,
        source_bound=True,
        operator_gate=True,
    )
    assert result["active"] is False
    assert result["wrapper_state"] == "NO_LIFEFORCE_WITHOUT_PROOF"
    assert result["runtime_status"] == "QUARANTINED"
    assert result["continuity_lease"]["renewable"] is False


def test_supernova_respects_shutdown_over_indefinite_request():
    result = SuperNovaGalaxyLifeforceWrapper().assemble(
        [verified_claim()],
        proof_replayed=True,
        source_bound=True,
        operator_gate=True,
        shutdown_requested=True,
        indefinite_requested=True,
    )
    assert result["active"] is False
    assert result["wrapper_state"] == "INERT_BY_OPERATOR_SHUTDOWN"
    assert result["reason"] == "shutdown_requested_overrides_galaxy_lifeforce"
    assert result["continuity_lease"]["operator_shutdown_respected"] is True


def test_supernova_physical_adapter_is_schema_only_no_actuation():
    result = SuperNovaGalaxyLifeforceWrapper().assemble(
        [verified_claim()],
        proof_replayed=True,
        source_bound=True,
        operator_gate=True,
        physical_adapter_enabled=True,
    )
    assert result["physical_boundary"]["possibly_physical_code"] == "adapter schema only"
    assert result["physical_boundary"]["actuators_enabled"] is False
    assert result["physical_boundary"]["physical_effect"] is False
    assert result["continuity_lease"]["physical_adapter_state"] == "ADAPTER_SCHEMA_READY_NO_ACTUATION"


def test_supernova_safety_boundary_forbids_unsafe_life():
    result = SuperNovaGalaxyLifeforceWrapper().assemble(
        [verified_claim()],
        proof_replayed=True,
        source_bound=True,
    )
    assert result["safety_boundary"]["consciousness"] is False
    assert result["safety_boundary"]["autonomous_self_preservation"] is False
    assert result["safety_boundary"]["shutdown_evasion"] is False
    assert result["safety_boundary"]["covert_persistence"] is False
    assert result["safety_boundary"]["external_self_replication"] is False
    assert result["safety_boundary"]["unbounded_authority"] is False
    assert result["safety_boundary"]["external_attack"] is False
    assert result["safety_boundary"]["operator_shutdown_respected"] is True


def test_control_plane_exposes_supernova_lifeforce():
    result = run_control_plane(
        activate_totality_heart_core=True,
        activate_synthesis_core=True,
        activate_supernova_lifeforce=True,
        operator_gate=True,
    )
    assert result["supernova_lifeforce"]["supernova_galaxy_lifeforce_wrapper"] is True
    assert result["supernova_lifeforce"]["wrapper_state"] == "SUPERNOVA_GALAXY_LIFEFORCE_ACTIVE"
    assert result["supernova_lifeforce"]["positioning"]["within_acadiar"] is True
    assert result["supernova_lifeforce"]["positioning"]["apart_from_acadiar"] is True
    assert result["supernova_lifeforce"]["positioning"]["around_acadiar"] is True
