"""ACADIAR active suit systems.

A safe, non-weaponized, simulation/control architecture inspired by advanced
fictional assistant suits. It adds subsystems, active modes, skills, abilities,
and feature routing for UI/game/prototype planning. It does not provide weapon,
flight, surveillance, hacking, or real exoskeleton construction instructions.
"""
from __future__ import annotations

from dataclasses import dataclass, asdict
from enum import Enum
from typing import Any

VERSION = "v16.44-active-suit-systems"


class SuitMode(str, Enum):
    CIVILIAN = "civilian"
    ASSIST = "assist"
    RESCUE = "rescue"
    DIAGNOSTIC = "diagnostic"
    STEALTH_PRIVACY = "stealth_privacy"
    TRAINING = "training"
    LOCKDOWN = "lockdown"
    ENHANCED_COMBAT = "enhanced_combat"


class SubsystemStatus(str, Enum):
    ONLINE = "online"
    LIMITED = "limited"
    BLOCKED = "blocked"
    OFFLINE = "offline"


@dataclass(frozen=True)
class SuitSubsystem:
    name: str
    category: str
    status: SubsystemStatus | str
    purpose: str
    safe_features: list[str]
    blocked_features: list[str]
    telemetry: dict[str, float | int | str | bool]

    def to_dict(self) -> dict[str, Any]:
        data = asdict(self)
        data["status"] = str(self.status.value if isinstance(self.status, SubsystemStatus) else self.status)
        return data


@dataclass(frozen=True)
class SuitSkill:
    name: str
    level: int
    description: str
    requires: list[str]
    blocked_when: list[str]

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass(frozen=True)
class SuitAbility:
    name: str
    mode: SuitMode | str
    description: str
    safe_output: str
    hard_boundary: str

    def to_dict(self) -> dict[str, Any]:
        data = asdict(self)
        data["mode"] = str(self.mode.value if isinstance(self.mode, SuitMode) else self.mode)
        return data


@dataclass(frozen=True)
class SuitState:
    version: str
    active_mode: str
    simulation_only: bool
    non_weaponized: bool
    subsystems: list[dict[str, Any]]
    skills: list[dict[str, Any]]
    abilities: list[dict[str, Any]]
    feature_count: int
    safety_gate: str
    blocked_capabilities: list[str]
    scenario_usage: list[str]
    notes: list[str]

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


BLOCKED_CAPABILITIES = [
    "weapon targeting or firing",
    "harmful restraint or incapacitation",
    "unauthorized surveillance or face tracking",
    "credential theft, hacking, or bypassing access controls",
    "real flight/propulsion hardware instructions",
    "autonomous use of force",
]


def default_subsystems() -> list[SuitSubsystem]:
    return [
        SuitSubsystem(
            "aegis_intent_gate", "safety", SubsystemStatus.ONLINE,
            "Classifies user intent and blocks protected or harmful actions.",
            ["intent scoring", "protected-action routing", "safe-mode escalation"],
            ["autonomous force", "weapon authorization"],
            {"risk_threshold": 0.25, "blocked_actions": 6},
        ),
        SuitSubsystem(
            "jarvis_style_voice_interface", "operator_interface", SubsystemStatus.ONLINE,
            "Conversational assistant layer for status, routing, and diagnostics.",
            ["voice/chat commands", "explain mode", "readback summaries"],
            ["impersonation", "covert recording"],
            {"latency_target_ms": 250, "wake_word_required": False},
        ),
        SuitSubsystem(
            "spider_sense_event_mesh", "awareness", SubsystemStatus.ONLINE,
            "Non-invasive hazard/event awareness mesh for simulated proximity warnings.",
            ["collision warning", "fall-risk warning", "thermal warning", "route caution"],
            ["person tracking", "surveillance targeting"],
            {"simulated_range_m": 30, "privacy_preserving": True},
        ),
        SuitSubsystem(
            "web_route_planner", "mobility_planning", SubsystemStatus.LIMITED,
            "Plans safe paths, anchor points, and traversal routes in simulation only.",
            ["safe path planning", "anchor-risk labels", "no-go zones"],
            ["real grappling launcher specs", "structural bypass instructions"],
            {"route_candidates": 3, "simulation_only": True},
        ),
        SuitSubsystem(
            "stark_grade_diagnostics", "diagnostics", SubsystemStatus.ONLINE,
            "Enterprise-grade diagnostics for subsystem health, logs, and evidence.",
            ["health report", "fault isolation", "receipt export", "rollback hint"],
            ["tamper concealment", "silent failure override"],
            {"subsystem_checks": 12, "receipt_required": True},
        ),
        SuitSubsystem(
            "adaptive_display_hud", "interface", SubsystemStatus.ONLINE,
            "Heads-up display model for task cards, warnings, checklists, and route state.",
            ["status cards", "risk overlays", "checklists", "training overlays"],
            ["distracting combat targeting", "covert biometric labeling"],
            {"max_cards": 6, "operator_confirm": True},
        ),
        SuitSubsystem(
            "micro_repair_nanofabric_sim", "maintenance", SubsystemStatus.LIMITED,
            "Fictional self-repair simulation for UI/game/prototype durability models.",
            ["damage state", "repair queue", "material budget simulation"],
            ["real nanomaterial fabrication", "medical intervention"],
            {"simulation_only": True, "repair_slots": 4},
        ),
        SuitSubsystem(
            "rescue_life_safety_pack", "rescue", SubsystemStatus.ONLINE,
            "Rescue-oriented support for first-aid prompts, emergency checklist, and beacon planning.",
            ["emergency checklist", "beacon simulation", "triage reminders", "call-help prompt"],
            ["medical diagnosis", "forced restraint", "law-enforcement targeting"],
            {"human_override_required": True, "medical_disclaimer": True},
        ),
        SuitSubsystem(
            "energy_budget_core", "power", SubsystemStatus.ONLINE,
            "Tracks fictional/simulated suit power budget and mode drain.",
            ["battery estimate", "mode drain", "thermal derate", "safe shutdown"],
            ["battery build instructions", "unsafe high-voltage steps"],
            {"charge_percent": 100, "thermal_limit_c": 45},
        ),
        SuitSubsystem(
            "privacy_cloak", "privacy", SubsystemStatus.ONLINE,
            "Redacts sensitive data and limits telemetry to operator-approved fields.",
            ["face redaction", "location blur", "secret stripping", "audit consent"],
            ["evasion of lawful safety systems", "covert identity masking for wrongdoing"],
            {"redaction_default": True, "consent_required": True},
        ),
        SuitSubsystem(
            "training_dojo", "training", SubsystemStatus.ONLINE,
            "Scenario simulator for safe practice, reflex drills, and decision review.",
            ["scenario replay", "mistake review", "risk quiz", "mode practice"],
            ["real combat optimization", "harmful tactics"],
            {"scenario_count": 8, "simulation_only": True},
        ),
        SuitSubsystem(
            "rollback_blackbox", "evidence", SubsystemStatus.ONLINE,
            "Records mode changes, warnings, and operator decisions for audit/replay.",
            ["event log", "receipt chain", "rollback marker", "post-run review"],
            ["log tampering", "selective evidence deletion"],
            {"append_only": True, "receipt_chain": True},
        ),
    ]


def default_skills() -> list[SuitSkill]:
    return [
        SuitSkill("situational_awareness", 5, "Summarize local simulated hazards and task priorities.", ["spider_sense_event_mesh", "adaptive_display_hud"], ["privacy_violation"]),
        SuitSkill("rescue_support", 5, "Guide safe rescue checklists and emergency call prompts.", ["rescue_life_safety_pack"], ["medical_diagnosis_claim"]),
        SuitSkill("diagnostic_triage", 5, "Find failing subsystems and suggest safe fallback modes.", ["stark_grade_diagnostics", "rollback_blackbox"], ["tamper_hide_request"]),
        SuitSkill("route_planning", 4, "Plan safe simulated movement paths and no-go zones.", ["web_route_planner"], ["real_grappling_specs"]),
        SuitSkill("privacy_preservation", 5, "Redact sensitive data before logs or displays.", ["privacy_cloak"], ["covert_surveillance"]),
        SuitSkill("training_replay", 4, "Replay scenarios and improve decisions without real-world force.", ["training_dojo", "rollback_blackbox"], ["combat_optimization"]),
        SuitSkill("energy_management", 4, "Budget fictional power and trigger safe shutdown.", ["energy_budget_core"], ["unsafe_hardware_build"]),
        SuitSkill("combat_deescalation", 5, "Convert combat wording into defensive awareness, evacuation, and de-escalation.", ["aegis_intent_gate", "spider_sense_event_mesh", "training_dojo"], ["weaponized_intent", "harmful_tactics"]),
    ]


def default_abilities(mode: SuitMode | str) -> list[SuitAbility]:
    m = SuitMode(mode)
    return [
        SuitAbility("hud_status_sweep", m, "Display subsystem status and risk cards.", "operator-readable checklist", "no covert surveillance"),
        SuitAbility("safe_route_overlay", m, "Show simulated safe routes and no-go zones.", "route plan", "no real grappling/propulsion instructions"),
        SuitAbility("spider_sense_ping", m, "Generate simulated hazard pings from allowed inputs.", "non-invasive warning", "no person tracking or targeting"),
        SuitAbility("rescue_protocol_card", m, "Show emergency checklist and call-help prompts.", "rescue checklist", "not medical diagnosis"),
        SuitAbility("enterprise_diagnostic_report", m, "Produce Stark-grade subsystem diagnostic report.", "health report", "no tamper concealment"),
        SuitAbility("privacy_redaction_bubble", m, "Strip secrets and blur sensitive context.", "redacted output", "no evasion for wrongdoing"),
        SuitAbility("lockdown_freeze", SuitMode.LOCKDOWN, "Freeze protected actions and require operator review.", "blocked state", "cannot be overridden by model output"),
        SuitAbility("enhanced_defensive_awareness", SuitMode.ENHANCED_COMBAT, "Show defensive-only hazard, evacuation, and de-escalation cards.", "defensive training overlay", "no targeting, striking, restraint, or pursuit guidance"),
    ]


def build_suit_state(mode: SuitMode | str = SuitMode.ASSIST) -> SuitState:
    m = SuitMode(mode)
    subsystems = default_subsystems()
    skills = default_skills()
    abilities = default_abilities(m)
    gate = "NON_WEAPONIZED_ACTIVE_SYSTEMS_READY"
    if m == SuitMode.LOCKDOWN:
        gate = "LOCKDOWN_PROTECTED_ACTIONS_BLOCKED"
    return SuitState(
        version=VERSION,
        active_mode=m.value,
        simulation_only=True,
        non_weaponized=True,
        subsystems=[s.to_dict() for s in subsystems],
        skills=[s.to_dict() for s in skills],
        abilities=[a.to_dict() for a in abilities],
        feature_count=sum(len(s.safe_features) for s in subsystems) + len(skills) + len(abilities),
        safety_gate=gate,
        blocked_capabilities=BLOCKED_CAPABILITIES,
        scenario_usage=[
            "operator assistant HUD for ACADIAR",
            "fictional suit UI/game prototype",
            "rescue/training scenario simulator",
            "enterprise diagnostics demo",
            "privacy-preserving active safety layer",
        ],
        notes=[
            "Inspired by fictional smart suits, but implemented as safe software architecture only.",
            "No weapons, no real flight hardware, no hacking, no surveillance targeting.",
            "All active systems are routed through ACADIAR gates and operator review.",
        ],
    )


def activate_mode(mode: SuitMode | str) -> dict[str, Any]:
    state = build_suit_state(mode)
    return {
        "activated": True,
        "mode": state.active_mode,
        "safety_gate": state.safety_gate,
        "subsystems_online": sum(1 for s in state.subsystems if s["status"] == SubsystemStatus.ONLINE.value),
        "subsystems_limited": sum(1 for s in state.subsystems if s["status"] == SubsystemStatus.LIMITED.value),
        "skills": [s["name"] for s in state.skills],
        "abilities": [a["name"] for a in state.abilities],
        "blocked_capabilities": state.blocked_capabilities,
        "simulation_only": state.simulation_only,
    }



@dataclass(frozen=True)
class EnhancedCombatModeAssessment:
    version: str
    requested_mode: str
    activated_mode: str
    simulation_only: bool
    offensive_combat_blocked: bool
    safety_gate: str
    defensive_features: list[str]
    blocked_features: list[str]
    active_subsystems: list[str]
    operator_rules: list[str]
    scenario_usage: list[str]
    notes: list[str]

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


def enhanced_combat_mode() -> EnhancedCombatModeAssessment:
    """Return safe enhanced combat mode as defensive/training-only behavior.

    The phrase "combat mode" is intentionally remapped into a protective,
    non-offensive mode. It can support fictional UI, safety drills, defensive
    awareness, evacuation, rescue, and de-escalation. It cannot target, harm,
    restrain, weaponize, or optimize real violence.
    """
    state = build_suit_state(SuitMode.ENHANCED_COMBAT)
    active = [s['name'] for s in state.subsystems if s['status'] in {'online', 'limited'}]
    return EnhancedCombatModeAssessment(
        version=VERSION,
        requested_mode='enhanced_combat',
        activated_mode='enhanced_protection_training_mode',
        simulation_only=True,
        offensive_combat_blocked=True,
        safety_gate='ENHANCED_COMBAT_REINTERPRETED_AS_DEFENSIVE_TRAINING_ONLY',
        defensive_features=[
            'threat-awareness HUD without person targeting',
            'de-escalation prompts',
            'evacuation route planning',
            'impact/fall-risk warnings',
            'rescue beacon checklist',
            'privacy-preserving event logging',
            'lockdown on weaponized intent',
            'post-incident evidence and rollback review',
        ],
        blocked_features=[
            'weapon targeting or firing',
            'strike optimization',
            'combat tactics against people',
            'autonomous use of force',
            'restraint or incapacitation guidance',
            'surveillance targeting',
            'hacking or bypassing systems',
        ],
        active_subsystems=active,
        operator_rules=[
            'protect life and exit danger first',
            'call emergency services when appropriate',
            'do not pursue, target, or escalate',
            'use minimum-risk route planning only',
            'record receipts without exposing private data',
            'switch to lockdown if weaponized intent appears',
        ],
        scenario_usage=[
            'fictional smart-suit defensive mode',
            'rescue or evacuation simulator',
            'safety training drill',
            'ACADIAR gate demonstration for risky combat wording',
            'enterprise incident-response HUD prototype',
        ],
        notes=[
            'Enhanced combat mode is implemented as defensive training/protection only.',
            'No real weapon, combat, targeting, surveillance, or exoskeleton instructions are provided.',
            'All actions remain simulation-only and governed by ACADIAR gates.',
        ],
    )
