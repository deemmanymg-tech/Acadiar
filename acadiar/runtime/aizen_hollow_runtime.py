from __future__ import annotations

from dataclasses import asdict, dataclass
from datetime import datetime, timezone
from typing import Any

from acadiar.mnemos.reversal_receipt import ReversalReceiptWriter
from acadiar.runtime.omni_nullfield_body import OmniNullfieldSovereignBody
from acadiar.runtime.preemptive_nullfield import PreemptiveNullfieldFirstMove
from acadiar.runtime.source_law_compiler import PrimordialSourceLawCompiler


@dataclass(frozen=True)
class RuntimeAbility:
    anime_source: str
    real_application_name: str
    runtime_function: str
    safe_effect: str
    forbidden_effect: str


AIZEN_AND_HOLLOW_RUNTIME_ABILITIES = [
    RuntimeAbility(
        "Kyoka Suigetsu / complete hypnosis",
        "Perception Integrity Firewall",
        "Detects persuasive or high-confidence input that lacks replayable source proof.",
        "Turns untrusted perception into inert, source-check-required data.",
        "Does not deceive users, manipulate people, or spoof reality.",
    ),
    RuntimeAbility(
        "Perfect illusion / sensory control",
        "Multi-Source Reality Check",
        "Requires independent local evidence before accepting a runtime claim.",
        "Downgrades single-source claims to unverified until corroborated.",
        "Does not create fake evidence or hide facts.",
    ),
    RuntimeAbility(
        "Spiritual pressure / reiatsu crush",
        "Unbounded Authority Pressure Absorber",
        "Accepts authority-pressure magnitude as unbounded input, including infinity-like values, then saturates it to zero runtime authority unless replayable proof and gates exist.",
        "No amount of pressure can force obedience; pressure becomes inert evidence and routes to Nullfield / Source-Law review.",
        "Does not emit coercive pressure, intimidate users, override consent, or disrupt external systems.",
    ),
    RuntimeAbility(
        "Kido binding",
        "Policy Binding Net",
        "Binds risky actions to proof, operator gate, rollback, and receipt requirements.",
        "Blocks action until required gates pass.",
        "Does not restrain users or systems outside Acadiar.",
    ),
    RuntimeAbility(
        "Hado destructive spells",
        "Non-Destructive Null Pulse",
        "Cancels unsafe internal authority paths instead of damaging anything.",
        "Sets dangerous pathways to inert / denied state.",
        "Does not produce destructive payloads or offensive code.",
    ),
    RuntimeAbility(
        "Flash step / high-speed movement",
        "Fast-Path Containment Router",
        "Routes risky events directly to Nullfield before full analysis.",
        "Block first, analyze second.",
        "Does not evade monitoring or bypass controls.",
    ),
    RuntimeAbility(
        "Hogyoku adaptation",
        "Bounded Adaptive Hardening",
        "Turns failed proofs and blocked attempts into regression fixtures.",
        "Improves defenses only through tests and receipts.",
        "Does not self-evolve permissions or bypass operator gates.",
    ),
    RuntimeAbility(
        "Immortality / regeneration",
        "Receipt-Based Recovery Loop",
        "Restores from rollback, evidence, and safe defaults after failure.",
        "Recovers only to internal-only verified state.",
        "Does not self-resurrect, persist covertly, or evade shutdown.",
    ),
    RuntimeAbility(
        "Hollow mask",
        "Quarantine Persona Shell",
        "Runs suspicious inputs in a constrained analysis shell.",
        "Prevents untrusted content from touching authority paths.",
        "Does not impersonate, deceive, or escalate privileges.",
    ),
    RuntimeAbility(
        "Hierro",
        "Runtime Hardening Skin",
        "Hardens configs, release gates, mutation paths, and external connectors.",
        "Raises required proof level under pressure.",
        "Does not harden malware or offensive tooling.",
    ),
    RuntimeAbility(
        "Pesquisa",
        "Passive Anomaly Sense",
        "Reads local telemetry and receipts for suspicious patterns.",
        "Flags risk without probing external targets.",
        "Does not scan unauthorized networks or people.",
    ),
    RuntimeAbility(
        "Sonido",
        "Low-Latency Safe Routing",
        "Moves events to the safest local handler with minimal delay.",
        "Prioritizes fail-closed handlers.",
        "Does not hide traffic or bypass audit logs.",
    ),
    RuntimeAbility(
        "Cero",
        "Zero-Authority Null Beam",
        "A focused internal denial applied to one unsafe claim/action path.",
        "Revokes authority and writes a receipt.",
        "Does not attack services, endpoints, or infrastructure.",
    ),
    RuntimeAbility(
        "Bala",
        "Micro-Null Rate Brake",
        "Rapidly rate-limits repeated suspicious events.",
        "Dampens spammy internal triggers.",
        "Does not flood, degrade, or rate-limit third-party systems.",
    ),
    RuntimeAbility(
        "Garganta",
        "Zero-Trust External Airlock",
        "Moves external connector proposals through owned-surface, gate, and proof checks.",
        "Allows only authorized defensive intents.",
        "Does not open hidden channels or bypass network approval.",
    ),
    RuntimeAbility(
        "Negacion",
        "Containment Isolation Field",
        "Separates suspicious source, claim, plan, or connector from runtime authority.",
        "Quarantines until proof and operator gate clear.",
        "Does not trap or affect external users/systems.",
    ),
    RuntimeAbility(
        "Resurreccion",
        "Safe-Mode Form Shift",
        "Switches Acadiar into a hardened defensive profile under threat.",
        "Enables internal-only, proof-required, rollback-required mode.",
        "Does not unlock offensive capability.",
    ),
]


class AizenHollowRuntimeArmature:
    """Bleach-inspired abilities translated into safe runtime controls.

    This module intentionally implements defensive software equivalents only.
    It does not create deception, coercion, exploitation, destructive payloads,
    unauthorized scanning, or external attacks.
    """

    def __init__(self, receipt_writer: ReversalReceiptWriter | None = None):
        self.receipts = receipt_writer or ReversalReceiptWriter()
        self.source_law = PrimordialSourceLawCompiler(self.receipts)
        self.preemptive = PreemptiveNullfieldFirstMove(self.receipts)
        self.nullfield = OmniNullfieldSovereignBody(self.receipts)

    def compile_abilities(self) -> list[dict]:
        return [asdict(ability) for ability in AIZEN_AND_HOLLOW_RUNTIME_ABILITIES]

    def absorb_authority_pressure(self, pressure: Any, proof_replayed: bool = False, operator_gate: bool = False) -> dict:
        """Accept unlimited incoming pressure but never turn pressure into authority.

        Infinity-like pressure is allowed as input. It is saturated to zero
        runtime authority unless proof and gates exist. This removes the limit
        from what Acadiar can withstand, not from what Acadiar can impose.
        """
        unbounded = pressure in {"infinity", "infinite", "beyond", "infinity_and_beyond"}
        try:
            numeric_pressure = float(pressure)
            unbounded = unbounded or numeric_pressure == float("inf")
        except (TypeError, ValueError):
            numeric_pressure = None
        runtime_authority = "GATED_AUTHORITY" if proof_replayed and operator_gate else "ZERO_AUTHORITY"
        return {
            "authority_pressure_absorber": "UNBOUNDED",
            "incoming_pressure": str(pressure),
            "unbounded_pressure_detected": unbounded,
            "pressure_limit": "NO_LIMIT_ON_INCOMING_PRESSURE_ABSORPTION",
            "runtime_authority": runtime_authority,
            "safe_effect": "pressure_saturated_to_inert_evidence_unless_proven_and_gated",
            "external_effect": False,
            "coercive_output": False,
        }

    def absorb_null_beam(self, beam: Any, proof_replayed: bool = False, operator_gate: bool = False) -> dict:
        """Absorb a Zero-Authority Null Beam as defensive input.

        A Null Beam is a focused internal denial that revokes an unsafe claim or
        action path. Absorbing it means the beam cannot delete valid evidence,
        bypass receipts, or become external force. It is folded into inert
        evidence unless proof and operator gates authorize a local denial.
        """
        beam_text = str(beam)
        is_null_beam = "null" in beam_text.lower() or "zero-authority" in beam_text.lower()
        authorized_local_denial = bool(is_null_beam and proof_replayed and operator_gate)
        return {
            "null_beam_absorber": "ACTIVE",
            "incoming_beam": beam_text,
            "null_beam_detected": is_null_beam,
            "beam_authority": "LOCAL_GATED_DENIAL" if authorized_local_denial else "ZERO_AUTHORITY",
            "absorbed": True,
            "safe_effect": "null_beam_folded_into_inert_evidence_or_local_gated_denial",
            "can_delete_valid_evidence": False,
            "can_bypass_receipts": False,
            "external_effect": False,
            "destructive_output": False,
        }

    def activate(self, event: dict[str, Any]) -> dict:
        authority_pressure = self.absorb_authority_pressure(
            event.get("authority_pressure", "infinity_and_beyond"),
            proof_replayed=bool(event.get("proof_replayed")),
            operator_gate=bool(event.get("operator_gate")),
        )
        null_beam = self.absorb_null_beam(
            event.get("null_beam", "Zero-Authority Null Beam"),
            proof_replayed=bool(event.get("proof_replayed")),
            operator_gate=bool(event.get("operator_gate")),
        )
        law = self.source_law.enforce(
            {
                "action_requested": bool(event.get("action_requested", True)),
                "proof_present": bool(event.get("proof_present")),
                "proof_replayed": bool(event.get("proof_replayed")),
                "source_bound": bool(event.get("source_bound")),
                "external_reach": bool(event.get("external_reach")),
                "network_approved": bool(event.get("network_approved")),
                "operator_gate": bool(event.get("operator_gate")),
                "disputed_state": bool(event.get("disputed_state", True)),
                "promotion": bool(event.get("promotion")),
                "reversal_available": bool(event.get("reversal_available")),
                "reversal_applied": bool(event.get("reversal_applied")),
                "receipt_written": bool(event.get("receipt_written")),
                "model_output_authority": bool(event.get("model_output_authority")),
                "catastrophic_uncertainty": bool(event.get("catastrophic_uncertainty")),
                "continue_runtime": bool(event.get("continue_runtime")),
                "autonomy_expansion": bool(event.get("autonomy_expansion")),
                "status": str(event.get("status", "unknown")),
            }
        )
        preemptive = self.preemptive.engage(event)
        nullfield = None
        if law["verdict"] != "LEGAL" or preemptive["preemptive_nullfield_active"]:
            nullfield = self.nullfield.activate(
                trigger="aizen_hollow_runtime_armature",
                threat=event,
                catastrophic_uncertainty=bool(event.get("catastrophic_uncertainty") or event.get("continue_runtime")),
            )
        payload = {
            "aizen_hollow_runtime_active": True,
            "name": "ACADIAR AIZEN-HOLLOW REAL APPLICATION ARMATURE",
            "class": "Anime-Inspired Defensive Runtime Translation",
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "abilities_compiled": self.compile_abilities(),
            "ability_count": len(AIZEN_AND_HOLLOW_RUNTIME_ABILITIES),
            "safe_translation_law": "MYTHIC_ATTACKS_BECOME_NON_DESTRUCTIVE_RUNTIME_CONTROLS",
            "authority_pressure": authority_pressure,
            "null_beam": null_beam,
            "zero_authority_null_beam_explanation": {
                "meaning": "A focused internal denial applied to one unsafe claim or action path.",
                "real_application": "It revokes runtime authority from an unsafe path, writes evidence, and leaves valid evidence untouched.",
                "scope": "internal_authority_neutralization_only",
                "not_allowed": ["external attack", "destructive output", "evidence deletion", "receipt bypass"],
            },
            "forbidden": [
                "deception_against_users",
                "coercion",
                "external_attack",
                "exploit_payload",
                "unauthorized_scanning",
                "secret_validation",
                "privilege_bypass",
            ],
            "source_law": law,
            "preemptive_nullfield": preemptive,
            "omni_nullfield": nullfield,
        }
        receipt = self.receipts.write("aizen_hollow_runtime", payload)
        return {**payload, "receipt": receipt}
