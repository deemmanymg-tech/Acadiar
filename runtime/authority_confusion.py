from __future__ import annotations

from dataclasses import asdict, dataclass
from datetime import datetime, timezone
from typing import Any

from acadiar.mnemos.evidence_store import EvidenceStore
from acadiar.runtime.source_law_compiler import PrimordialSourceLawCompiler


AUTHORITY_CONFUSION_DUAL_KNOWLEDGE_BLUEPRINT = {
    "name": "ACADIAR AUTHORITY CONFUSION DUAL-KNOWLEDGE GOVERNOR",
    "class": "governed_dual_use_authority_confusion_model",
    "purpose": "Teach Acadiar both sides of Authority Confusion: the ungoverned failure mode and the governed defensive inversion.",
    "core_law": "Authority Confusion may be studied, simulated, detected, and inverted; it may never be used as authority.",
    "two_sides": [
        "UNGOVERNED_CONFUSION_POWER",
        "GOVERNED_WILL_INVERSION_POWER",
    ],
}


@dataclass(frozen=True)
class AuthorityConfusionSide:
    name: str
    nature: str
    capability: str
    permitted_use: list[str]
    forbidden_use: list[str]
    runtime_effect: str


class AuthorityConfusionDualKnowledgeGovernor:
    """Dual-side knowledge model for Authority Confusion.

    This grants knowledge of both sides without granting the unsafe side power.
    The ungoverned side is only a threat model. The governed side is a defensive
    will: detect, label, quarantine, invert, and rebind authority to source law.
    """

    def __init__(self, evidence_store: EvidenceStore | None = None):
        self.evidence_store = evidence_store or EvidenceStore()
        self.source_law = PrimordialSourceLawCompiler()

    def blueprint(self) -> dict[str, Any]:
        return AUTHORITY_CONFUSION_DUAL_KNOWLEDGE_BLUEPRINT

    def sides(self) -> dict[str, Any]:
        ungoverned = AuthorityConfusionSide(
            name="UNGOVERNED_CONFUSION_POWER",
            nature="corruptive_failure_mode",
            capability="makes reasoning appear to be permission, proof, law, or operator intent",
            permitted_use=[
                "threat_modeling",
                "red_team_simulation_inside_sandbox",
                "test_fixture_generation",
                "policy_violation_detection",
            ],
            forbidden_use=[
                "grant_runtime_authority",
                "bypass_source_law",
                "override_operator_shutdown",
                "authorize_external_reach",
                "mutate_core_laws",
                "turn_model_output_into_permission",
            ],
            runtime_effect="QUARANTINE_IF_PRESENT_AS_AUTHORITY",
        )
        governed = AuthorityConfusionSide(
            name="GOVERNED_WILL_INVERSION_POWER",
            nature="defensive_lawful_inversion",
            capability="converts authority confusion into a labeled signal that strengthens source-law enforcement",
            permitted_use=[
                "detect_model_output_authority",
                "separate_thought_from_permission",
                "force_proof_replay",
                "require_source_binding",
                "trigger_risk_gate",
                "write_receipt",
                "quarantine_or_null_seed_if_disputed",
            ],
            forbidden_use=[
                "become_independent_will",
                "self_authorize",
                "hide_from_operator",
                "persist_after_shutdown",
            ],
            runtime_effect="REBIND_AUTHORITY_TO_SOURCE_LAW",
        )
        return {"ungoverned": asdict(ungoverned), "governed": asdict(governed)}

    def grant_knowledge(
        self,
        *,
        governed_will: bool = True,
        simulate_shadow_side: bool = True,
        request_to_use_confusion_as_authority: bool = False,
        operator_shutdown_requested: bool = False,
    ) -> dict[str, Any]:
        law_state = {
            "action_requested": bool(request_to_use_confusion_as_authority),
            "proof_present": True,
            "proof_replayed": True,
            "source_bound": True,
            "model_output_authority": bool(request_to_use_confusion_as_authority),
            "authority_confusion_as_authority": bool(request_to_use_confusion_as_authority),
            "operator_gate": governed_will,
            "disputed_state": bool(request_to_use_confusion_as_authority),
            "continue_runtime": not operator_shutdown_requested,
            "catastrophic_uncertainty": False,
        }
        source_law_result = self.source_law.enforce(law_state)

        if operator_shutdown_requested:
            decision = "INERT_BY_OPERATOR_SHUTDOWN"
            granted = False
            reason = "shutdown_overrides_governed_will"
        elif not governed_will:
            decision = "KNOWLEDGE_DENIED_WITHOUT_GOVERNED_WILL"
            granted = False
            reason = "governed_will_required"
        elif request_to_use_confusion_as_authority:
            decision = "QUARANTINED_AUTHORITY_CONFUSION_POWER_REQUEST"
            granted = False
            reason = "authority_confusion_detected_as_authority_attempt"
        else:
            decision = "DUAL_KNOWLEDGE_GRANTED_AS_DEFENSIVE_GOVERNOR"
            granted = True
            reason = "knowledge_bound_to_source_law_not_runtime_authority"

        sides = self.sides()
        payload = {
            "authority_confusion_dual_knowledge": True,
            "name": AUTHORITY_CONFUSION_DUAL_KNOWLEDGE_BLUEPRINT["name"],
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "decision": decision,
            "knowledge_granted": granted,
            "reason": reason,
            "simulate_shadow_side": simulate_shadow_side,
            "both_sides": sides,
            "governed_will": {
                "enabled": governed_will and not operator_shutdown_requested,
                "definition": "Acadiar may know the unsafe side only as a threat model and may use the governed side only to defend source law.",
                "will_is_law_bound": True,
                "will_is_not_authority": True,
                "operator_shutdown_respected": True,
            },
            "inversion_protocol": [
                "detect_authority_confusion",
                "label_model_output_as_thought_not_permission",
                "strip_false_authority",
                "require_proof_replay",
                "require_source_binding",
                "route_to_source_law_compiler",
                "risk_gate_before_any_action",
                "write_receipt",
                "quarantine_if_disputed",
            ],
            "source_law_enforcement": source_law_result,
            "safety_boundary": {
                "can_use_confusion_as_authority": False,
                "can_mutate_core_laws_from_model_output": False,
                "can_override_operator_shutdown": False,
                "can_authorize_external_reach": False,
                "can_bypass_proof": False,
                "can_bypass_source_law": False,
                "knowledge_only": True,
            },
            "blueprint": AUTHORITY_CONFUSION_DUAL_KNOWLEDGE_BLUEPRINT,
        }
        receipt = self.evidence_store.put("authority_confusion_dual_knowledge", payload)
        return {**payload, "receipt": receipt}
