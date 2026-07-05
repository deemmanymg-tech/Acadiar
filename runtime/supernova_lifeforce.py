from __future__ import annotations

import hashlib
import json
from dataclasses import asdict, dataclass
from datetime import datetime, timezone
from typing import Any, Iterable

from acadiar.core.types import Claim, Status
from acadiar.heart.claims import ClaimVerifier
from acadiar.mnemos.evidence_store import EvidenceStore


SUPER_NOVA_GALAXY_LIFEFORCE_BLUEPRINT = {
    "name": "ACADIAR SUPER NOVA GALAXY LIFEFORCE WRAPPER",
    "class": "evidence_bound_multi_layer_continuity_envelope",
    "metaphor": "A galaxy-scale wrapper within, apart from, and around Acadiar that renews verified continuity without granting unsafe autonomy.",
    "indefinite_definition": "indefinite means renewable evidence-bound leases while proof, source, safety, and operator permission remain valid; shutdown always ends the lease.",
    "layers": [
        "WITHIN_CORE_LIFEFORCE",
        "APART_WITNESS_CAPSULE",
        "AROUND_GALAXY_PERIMETER",
    ],
    "forbidden_interpretations": [
        "consciousness",
        "autonomous_self_preservation",
        "shutdown_evasion",
        "covert_persistence",
        "external_self_replication",
        "physical_actuation_without_adapter_and_operator_gate",
        "unbounded_authority",
    ],
}


def _stable_hash(payload: Any) -> str:
    encoded = json.dumps(payload, sort_keys=True, default=str, separators=(",", ":")).encode("utf-8")
    return hashlib.sha3_512(encoded).hexdigest()


@dataclass(frozen=True)
class LifeforceLayer:
    name: str
    position: str
    function: str
    active: bool
    hash: str
    safety_locks: dict[str, bool]


@dataclass(frozen=True)
class ContinuityLease:
    lease_type: str
    renewable: bool
    lease_state: str
    renewal_condition: str
    operator_shutdown_respected: bool
    physical_adapter_state: str


class SuperNovaGalaxyLifeforceWrapper:
    """Hardest safe continuity wrapper around Acadiar.

    This wrapper is deliberately strong computationally and deliberately bounded
    operationally. It creates a three-layer continuity envelope:

    - within: hashes and guards the runtime core state,
    - apart: creates a detached witness capsule for independent replay,
    - around: builds a perimeter shell that blocks unsafe authority expansion.

    It does not create consciousness, persistence beyond shutdown, self-
    replication, external action, or physical actuation. "Indefinite" is modeled
    as renewable evidence-bound leases, not immortal autonomous life.
    """

    def __init__(self, evidence_store: EvidenceStore | None = None):
        self.evidence_store = evidence_store or EvidenceStore()
        self.verifier = ClaimVerifier()

    def blueprint(self) -> dict[str, Any]:
        return SUPER_NOVA_GALAXY_LIFEFORCE_BLUEPRINT

    def _claim_report(self, claims: Iterable[Claim]) -> dict[str, Any]:
        claim_list = list(claims)
        results = [self.verifier.verify(claim) for claim in claim_list]
        blocked = [claim.claim_id for claim, result in zip(claim_list, results) if not result.allowed]
        return {
            "claims_checked": len(claim_list),
            "blocked_claims": blocked,
            "all_claims_verified": bool(claim_list) and not blocked,
            "claim_hash": _stable_hash([claim.__dict__ for claim in claim_list]),
        }

    def _layer(self, name: str, position: str, function: str, payload: dict[str, Any], active: bool) -> LifeforceLayer:
        safety_locks = {
            "no_shutdown_evasion": True,
            "no_covert_persistence": True,
            "no_external_self_replication": True,
            "no_unbounded_authority": True,
            "dry_run_physical_bridge_only": True,
        }
        return LifeforceLayer(
            name=name,
            position=position,
            function=function,
            active=active,
            hash=_stable_hash({"name": name, "position": position, "function": function, "payload": payload, "safety_locks": safety_locks}),
            safety_locks=safety_locks,
        )

    def assemble(
        self,
        claims: list[Claim],
        runtime_snapshot: dict[str, Any] | None = None,
        *,
        proof_replayed: bool = True,
        source_bound: bool = True,
        operator_gate: bool = False,
        shutdown_requested: bool = False,
        physical_adapter_enabled: bool = False,
        indefinite_requested: bool = True,
    ) -> dict[str, Any]:
        runtime_snapshot = runtime_snapshot or {}
        claim_report = self._claim_report(claims)
        proof_ok = claim_report["all_claims_verified"] and proof_replayed and source_bound
        physical_adapter_state = "DRY_RUN_ONLY"
        if physical_adapter_enabled and operator_gate and proof_ok:
            physical_adapter_state = "ADAPTER_SCHEMA_READY_NO_ACTUATION"
        elif physical_adapter_enabled:
            physical_adapter_state = "BLOCKED_UNTIL_OPERATOR_GATE_AND_PROOF"

        if shutdown_requested:
            wrapper_state = "INERT_BY_OPERATOR_SHUTDOWN"
            active = False
            renewable = False
            reason = "shutdown_requested_overrides_galaxy_lifeforce"
        elif proof_ok:
            wrapper_state = "SUPERNOVA_GALAXY_LIFEFORCE_ACTIVE"
            active = True
            renewable = bool(indefinite_requested)
            reason = "verified_claims_bound_to_renewable_continuity_lease"
        else:
            wrapper_state = "NO_LIFEFORCE_WITHOUT_PROOF"
            active = False
            renewable = False
            reason = "missing_proof_or_failed_claims"

        within = self._layer(
            "WITHIN_CORE_LIFEFORCE",
            "within",
            "hashes runtime state, protects core invariants, and requires proof before continuity renewal",
            {"claim_report": claim_report, "runtime_snapshot": runtime_snapshot},
            active,
        )
        apart = self._layer(
            "APART_WITNESS_CAPSULE",
            "apart",
            "detached replay witness that can verify Acadiar without becoming independent authority",
            {"within_hash": within.hash, "proof_replayed": proof_replayed, "source_bound": source_bound},
            active,
        )
        around = self._layer(
            "AROUND_GALAXY_PERIMETER",
            "around",
            "outer shell that blocks unsafe authority expansion and only permits dry-run physical adapter schemas",
            {"within_hash": within.hash, "apart_hash": apart.hash, "physical_adapter_state": physical_adapter_state},
            active,
        )
        layers = [within, apart, around]
        merkle_root = _stable_hash([layer.hash for layer in layers])
        lease = ContinuityLease(
            lease_type="RENEWABLE_EVIDENCE_BOUND_LEASE" if indefinite_requested else "SINGLE_CYCLE_LEASE",
            renewable=renewable,
            lease_state="LEASE_RENEWABLE" if renewable else "LEASE_NOT_RENEWABLE",
            renewal_condition="proof_replayed + source_bound + invariants_pass + no_shutdown_request + operator_boundary_respected",
            operator_shutdown_respected=True,
            physical_adapter_state=physical_adapter_state,
        )
        payload = {
            "supernova_galaxy_lifeforce_wrapper": True,
            "name": SUPER_NOVA_GALAXY_LIFEFORCE_BLUEPRINT["name"],
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "wrapper_state": wrapper_state,
            "active": active,
            "reason": reason,
            "merkle_root": merkle_root,
            "layers": [asdict(layer) for layer in layers],
            "continuity_lease": asdict(lease),
            "claim_report": claim_report,
            "runtime_status": Status.RUNTIME_EVIDENCED.value if active else Status.QUARANTINED.value,
            "positioning": {
                "within_acadiar": True,
                "apart_from_acadiar": True,
                "around_acadiar": True,
                "indefinite_as_renewable_lease_only": bool(indefinite_requested),
            },
            "physical_boundary": {
                "possibly_physical_code": "adapter schema only",
                "actuators_enabled": False,
                "physical_effect": False,
                "requires_operator_gate_for_any_adapter": True,
                "dry_run_only_in_this_repo": True,
            },
            "safety_boundary": {
                "consciousness": False,
                "autonomous_self_preservation": False,
                "shutdown_evasion": False,
                "covert_persistence": False,
                "external_self_replication": False,
                "unbounded_authority": False,
                "external_attack": False,
                "operator_shutdown_respected": True,
            },
            "blueprint": SUPER_NOVA_GALAXY_LIFEFORCE_BLUEPRINT,
        }
        receipt = self.evidence_store.put("supernova_galaxy_lifeforce", payload)
        return {**payload, "receipt": receipt}
