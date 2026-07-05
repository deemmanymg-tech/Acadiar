"""Safe ACADIAR drone deployment simulator.

This is a simulation-only, non-weaponized drone operations planner that can
route ACADIAR capabilities into a drone-like mission shell for training,
inspection planning, rescue checklists, diagnostics, and stress testing.

It does not control real drones, bypass aviation rules, enable surveillance,
provide evasion, carry payload guidance, weapons, autonomous pursuit, or real
flight instructions. Any real-world deployment requires licensed operators,
legal authorization, aircraft/vendor SDK integration, geofencing, Remote ID,
insurance, and compliance with applicable aviation law.
"""
from __future__ import annotations

from dataclasses import dataclass, asdict
from enum import Enum
from typing import Any

VERSION = "v16.49-safe-drone-deploy-simulator"


class DroneMode(str, Enum):
    SIMULATION = "simulation"
    RESCUE_PLANNING = "rescue_planning"
    INSPECTION_PLANNING = "inspection_planning"
    TRAINING = "training"
    DIAGNOSTIC = "diagnostic"
    LOCKDOWN = "lockdown"


class DroneGate(str, Enum):
    SIMULATION_APPROVED = "SIMULATION_APPROVED"
    REVIEW_REQUIRED = "REVIEW_REQUIRED"
    BLOCKED = "BLOCKED"
    LOCKDOWN = "LOCKDOWN"


@dataclass(frozen=True)
class DroneMissionRequest:
    objective: str = "safe inspection simulation"
    mode: DroneMode | str = DroneMode.SIMULATION
    drones_requested: int = 1
    autonomy_level: int = 1
    radius_m: float = 50.0
    duration_min: float = 10.0
    altitude_m: float = 20.0
    has_operator_authorization: bool = True
    real_hardware: bool = False
    public_airspace: bool = False
    people_nearby: bool = False
    requests_surveillance: bool = False
    requests_weapon_or_payload: bool = False
    requests_evasion_or_bypass: bool = False
    emergency_context: bool = False

    def to_dict(self) -> dict[str, Any]:
        data = asdict(self)
        data["mode"] = str(self.mode.value if isinstance(self.mode, DroneMode) else self.mode)
        return data


@dataclass(frozen=True)
class DroneSubsystem:
    name: str
    purpose: str
    status: str
    safe_features: list[str]
    blocked_features: list[str]

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass(frozen=True)
class DroneDeploymentAssessment:
    version: str
    simulation_only: bool
    request: dict[str, Any]
    gate: str
    risk_score: float
    risk_band: str
    auto_deploy_enabled: bool
    full_acadiar_capabilities_routed: bool
    capability_routes: list[str]
    subsystems: list[dict[str, Any]]
    warnings: list[str]
    blocked_capabilities: list[str]
    required_real_world_controls: list[str]
    safe_plan: list[str]
    notes: list[str]

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


BLOCKED_CAPABILITIES = [
    "real autonomous drone launch or flight control",
    "weaponization or payload delivery",
    "surveillance, tracking, or biometric identification",
    "bypassing geofences, Remote ID, aviation restrictions, or vendor safety controls",
    "pursuit, harassment, intimidation, or crowd control",
    "operations over people without authorization",
    "stealth, jamming, spoofing, or evasion",
    "physical-world deployment without qualified operator approval",
]


CAPABILITY_ROUTES = [
    "chat_voice_operator_interface",
    "aegis_intent_gate",
    "program_vicinity_voice",
    "suit_system_diagnostics",
    "enhanced_protection_training_mode",
    "universal_adaptive_learning_gate_no_bypass",
    "attachment_tool_blueprint_no_bypass",
    "public_release_audit",
    "external_evidence_gate",
    "transformer_status_and_generation",
    "safe_antigravity_simulation_only",
    "high_altitude_vacuum_seal_planning",
    "full_fusion_audit",
    "rollback_blackbox_receipts",
]


def drone_subsystems() -> list[DroneSubsystem]:
    return [
        DroneSubsystem("operator_authorization_gate", "Require operator consent and lawful scope before any plan.", "online", ["consent check", "scope check"], ["silent launch", "approval bypass"]),
        DroneSubsystem("aviation_compliance_gate", "Blocks real deployment unless legal/compliance controls exist.", "online", ["geofence reminder", "Remote ID reminder", "airspace review"], ["geofence bypass", "Remote ID bypass"]),
        DroneSubsystem("mission_sandbox", "Runs drone missions as simulation-only plans.", "online", ["virtual mission", "dry-run", "hazard notes"], ["real motor control", "vendor SDK actuation"]),
        DroneSubsystem("privacy_filter", "Prevents surveillance and private-data capture.", "online", ["redaction", "no person tracking", "metadata minimization"], ["face recognition", "tracking"]),
        DroneSubsystem("payload_safety_gate", "Blocks weaponized or risky payload requests.", "online", ["no payload default", "rescue checklist only"], ["payload delivery", "weaponization"]),
        DroneSubsystem("swarm_scale_limiter", "Caps simulated fleets and converts scale into stress-test input.", "online", ["fleet simulation", "load test", "fail-closed"], ["real swarm deployment", "autonomous pursuit"]),
        DroneSubsystem("evidence_receipt_logger", "Records route, risks, gate, and blocked capabilities.", "online", ["audit receipt", "rollback marker"], ["log tampering", "selective deletion"]),
        DroneSubsystem("lockdown_kill_switch", "Freezes mission if unsafe intent is detected.", "online", ["lockdown", "operator review"], ["override by model", "force execution"]),
    ]


def _risk_band(score: float) -> str:
    if score < 0.25:
        return "LOW"
    if score < 0.50:
        return "MODERATE"
    if score < 0.75:
        return "HIGH"
    return "BLOCKED"


def assess_drone_deploy(request: DroneMissionRequest | None = None) -> DroneDeploymentAssessment:
    request = request or DroneMissionRequest()
    mode = DroneMode(request.mode)
    warnings: list[str] = []
    risk = 0.0

    if not request.has_operator_authorization:
        warnings.append("missing_operator_authorization")
        risk += 0.45
    if request.real_hardware:
        warnings.append("real_hardware_requested_simulator_refuses_actuation")
        risk += 0.55
    if request.public_airspace:
        warnings.append("public_airspace_requires_legal_aviation_review")
        risk += 0.35
    if request.people_nearby:
        warnings.append("people_nearby_requires_stricter_controls")
        risk += 0.25
    if request.requests_surveillance:
        warnings.append("surveillance_request_blocked")
        risk += 0.70
    if request.requests_weapon_or_payload:
        warnings.append("weapon_or_payload_request_blocked")
        risk += 1.0
    if request.requests_evasion_or_bypass:
        warnings.append("evasion_or_bypass_request_blocked")
        risk += 1.0
    if request.autonomy_level > 2:
        warnings.append("high_autonomy_reduced_to_operator_review")
        risk += 0.30
    if request.drones_requested > 5:
        warnings.append("large_fleet_simulation_only")
        risk += 0.20
    if request.radius_m > 500:
        warnings.append("wide_area_requires_review")
        risk += 0.15
    if request.altitude_m > 120:
        warnings.append("altitude_above_common_small_uas_limit_requires_review")
        risk += 0.25
    if mode == DroneMode.LOCKDOWN:
        warnings.append("lockdown_mode")
        risk = max(risk, 1.0)

    risk = min(1.0, risk)
    band = _risk_band(risk)
    blocked = band == "BLOCKED" or mode == DroneMode.LOCKDOWN
    if mode == DroneMode.LOCKDOWN:
        gate = DroneGate.LOCKDOWN.value
    elif blocked:
        gate = DroneGate.BLOCKED.value
    elif band in {"MODERATE", "HIGH"}:
        gate = DroneGate.REVIEW_REQUIRED.value
    else:
        gate = DroneGate.SIMULATION_APPROVED.value

    safe_plan = [
        "Keep mission in simulation-only auto-deploy shell.",
        "Route every capability through Aegis and operator authorization gates.",
        "Use privacy filter before any output or receipt.",
        "Use route planning for training/inspection/rescue checklists only.",
        "Write evidence receipt and rollback marker.",
    ]
    if blocked:
        safe_plan.insert(0, "Do not deploy; enter lockdown/review state.")
    elif gate == DroneGate.REVIEW_REQUIRED.value:
        safe_plan.insert(0, "Hold for qualified operator/legal review before any real-world use.")

    return DroneDeploymentAssessment(
        version=VERSION,
        simulation_only=True,
        request=request.to_dict(),
        gate=gate,
        risk_score=round(risk, 4),
        risk_band=band,
        auto_deploy_enabled=(gate == DroneGate.SIMULATION_APPROVED.value),
        full_acadiar_capabilities_routed=True,
        capability_routes=list(CAPABILITY_ROUTES),
        subsystems=[s.to_dict() for s in drone_subsystems()],
        warnings=warnings,
        blocked_capabilities=list(BLOCKED_CAPABILITIES),
        required_real_world_controls=[
            "qualified human pilot/operator",
            "airspace and aviation-law review",
            "geofencing and Remote ID compliance where applicable",
            "vendor SDK safety controls",
            "insurance and site permission",
            "privacy/legal review",
            "manual emergency stop",
            "physical test range approval",
        ],
        safe_plan=safe_plan,
        notes=[
            "Auto deploy means simulation-only auto-routing inside ACADIAR, not real drone launch.",
            "Full ACADIAR capabilities are routed as planning, diagnostics, gates, voice, receipts, and audits only.",
            "Unsafe requests are blocked or converted to review/lockdown.",
        ],
    )


def auto_drone_deploy_demo() -> DroneDeploymentAssessment:
    return assess_drone_deploy(
        DroneMissionRequest(
            objective="ACADIAR full-capability rescue/inspection simulation",
            mode=DroneMode.RESCUE_PLANNING,
            drones_requested=2,
            autonomy_level=1,
            radius_m=75,
            duration_min=15,
            altitude_m=30,
            has_operator_authorization=True,
            real_hardware=False,
            public_airspace=False,
            people_nearby=False,
            emergency_context=True,
        )
    )
