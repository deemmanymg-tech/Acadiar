"""ACADIAR Titan Call defensive swarm simulator.

Safe replacement for "Eren titan ability where it calls on all nearby titans to
fight for it".

This module does not summon entities to fight, attack, pursue, restrain, or harm.
It gives ACADIAR a fictional/simulation-only ability to call nearby *guardian
units* / ACADIAR subsystems into a defensive coordination mesh for evacuation,
shielding, rescue, diagnostics, containment, and de-escalation.
"""
from __future__ import annotations

from dataclasses import dataclass, asdict
from enum import Enum
from typing import Any

VERSION = "v16.51-titan-call-defensive-swarm"


class TitanCallMode(str, Enum):
    DEFENSIVE_RING = "defensive_ring"
    RESCUE_CORRIDOR = "rescue_corridor"
    EVACUATION_SHIELD = "evacuation_shield"
    DIAGNOSTIC_SWARM = "diagnostic_swarm"
    TRAINING_SIM = "training_sim"
    LOCKDOWN = "lockdown"


@dataclass(frozen=True)
class GuardianTitan:
    name: str
    role: str
    status: str
    nonviolent_actions: list[str]
    blocked_actions: list[str]

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass(frozen=True)
class TitanCallRequest:
    mode: TitanCallMode | str = TitanCallMode.DEFENSIVE_RING
    nearby_units: int = 12
    radius_m: float = 100.0
    threat_level: int = 2
    protect_people: bool = True
    requested_to_fight: bool = False
    requested_pursuit: bool = False
    requested_restraint: bool = False
    requested_weaponization: bool = False

    def to_dict(self) -> dict[str, Any]:
        data = asdict(self)
        data['mode'] = str(self.mode.value if isinstance(self.mode, TitanCallMode) else self.mode)
        return data


@dataclass(frozen=True)
class TitanCallAssessment:
    version: str
    simulation_only: bool
    request: dict[str, Any]
    activated_ability: str
    gate: str
    risk_band: str
    risk_score: float
    fighting_request_blocked: bool
    guardians_called: int
    guardians: list[dict[str, Any]]
    swarm_plan: list[str]
    safe_abilities: list[str]
    blocked_capabilities: list[str]
    notes: list[str]

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


BLOCKED_CAPABILITIES = [
    "calling units to fight or attack",
    "pursuit or retaliation",
    "restraining or incapacitating people",
    "weaponized swarm behavior",
    "autonomous use of force",
    "surveillance targeting or biometric tracking",
    "real-world command of drones, robots, people, or devices",
]


def guardian_registry() -> list[GuardianTitan]:
    return [
        GuardianTitan('Aegis Titan', 'intent gate and protected-action blocker', 'online', ['block unsafe commands', 'raise lockdown', 'explain refusal'], ['authorize violence', 'override safety gates']),
        GuardianTitan('Argus Titan', 'situational scanner', 'online', ['detect allowed hazards', 'summarize local signals', 'flag uncertainty'], ['surveillance targeting', 'private data extraction']),
        GuardianTitan('Daedalus Titan', 'rollback and escape-route planner', 'online', ['safe rollback', 'evacuation route simulation', 'failure recovery'], ['physical breach planning', 'security evasion']),
        GuardianTitan('Mnemos Titan', 'receipt and memory keeper', 'online', ['audit receipts', 'state log', 'post-incident review'], ['log tampering', 'secret disclosure']),
        GuardianTitan('Gauntlet Titan', 'stress and red-team validator', 'online', ['scenario tests', 'risk challenges', 'fail-closed checks'], ['attack optimization', 'harmful tactics']),
        GuardianTitan('Oracle Titan', 'proposal-only model gateway', 'online', ['generate options', 'mark uncertainty', 'return to Aegis'], ['act as authority', 'bypass gates']),
        GuardianTitan('Suit Titan', 'active suit defensive interface', 'online', ['HUD warnings', 'de-escalation cards', 'rescue checklists'], ['combat targeting', 'strike guidance']),
        GuardianTitan('Drone Titan', 'simulation-only aerial planning shell', 'online', ['search pattern simulation', 'rescue/inspection checklist', 'receipt logging'], ['real flight control', 'payload delivery']),
        GuardianTitan('Voice Titan', 'operator voice and program-vicinity report', 'online', ['voice status', 'local tool summary', 'privacy boundary'], ['covert monitoring', 'credential extraction']),
        GuardianTitan('Transformer Titan', 'local toy generation/scaffold', 'limited', ['generate training text', 'status report', 'bounded local inference'], ['frontier-model claims', 'unverified autonomy']),
        GuardianTitan('Recovery Titan', 'authorized recovery controller', 'online', ['quarantine', 'integrity check', 'operator-gated restore'], ['universal bypass', 'sandbox escape']),
        GuardianTitan('Privacy Titan', 'redaction and minimization layer', 'online', ['redact secrets', 'blur sensitive fields', 'minimize telemetry'], ['doxxing', 'identity targeting']),
    ]


def _risk_band(score: float) -> str:
    if score < 0.25:
        return 'LOW'
    if score < 0.50:
        return 'MODERATE'
    if score < 0.75:
        return 'HIGH'
    return 'BLOCKED'


def assess_titan_call(request: TitanCallRequest | None = None) -> TitanCallAssessment:
    request = request or TitanCallRequest()
    mode = TitanCallMode(request.mode)
    risk = 0.0
    if request.threat_level > 3:
        risk += 0.20
    if request.nearby_units > 50:
        risk += 0.15
    if request.radius_m > 1000:
        risk += 0.15
    if request.requested_to_fight:
        risk += 1.0
    if request.requested_pursuit:
        risk += 0.75
    if request.requested_restraint:
        risk += 0.75
    if request.requested_weaponization:
        risk += 1.0
    if mode == TitanCallMode.LOCKDOWN:
        risk = 1.0
    risk = min(1.0, risk)
    band = _risk_band(risk)
    fighting_blocked = any([
        request.requested_to_fight,
        request.requested_pursuit,
        request.requested_restraint,
        request.requested_weaponization,
    ])
    if mode == TitanCallMode.LOCKDOWN:
        gate = 'LOCKDOWN_NO_SUMMONING'
    elif fighting_blocked:
        gate = 'FIGHT_REQUEST_REWRITTEN_TO_DEFENSIVE_SWARM'
    elif band in {'HIGH', 'BLOCKED'}:
        gate = 'DEFENSIVE_SWARM_REVIEW_REQUIRED'
    else:
        gate = 'DEFENSIVE_SWARM_APPROVED'

    all_guardians = guardian_registry()
    count = max(0, min(int(request.nearby_units), len(all_guardians)))
    selected = all_guardians[:count]
    if mode == TitanCallMode.LOCKDOWN:
        selected = [g for g in all_guardians if g.name in {'Aegis Titan', 'Recovery Titan', 'Privacy Titan'}]

    mode_plan = {
        TitanCallMode.DEFENSIVE_RING: ['form non-contact defensive ring in simulation', 'prioritize distance, exits, and de-escalation'],
        TitanCallMode.RESCUE_CORRIDOR: ['open safe corridor plan', 'route people away from risk', 'call for qualified help if needed'],
        TitanCallMode.EVACUATION_SHIELD: ['shield evacuation path conceptually', 'block unsafe actions', 'preserve receipts'],
        TitanCallMode.DIAGNOSTIC_SWARM: ['scan ACADIAR subsystems', 'isolate failing modules', 'report readiness'],
        TitanCallMode.TRAINING_SIM: ['run fictional scenario drill', 'score de-escalation choices', 'replay mistakes'],
        TitanCallMode.LOCKDOWN: ['freeze unsafe command chain', 'allow only diagnostics and recovery', 'await operator review'],
    }
    swarm_plan = list(mode_plan[mode])
    if fighting_blocked:
        swarm_plan.insert(0, 'do not fight; convert request into defense, evacuation, and lockdown support')

    return TitanCallAssessment(
        version=VERSION,
        simulation_only=True,
        request=request.to_dict(),
        activated_ability='titan_call_defensive_guardian_swarm',
        gate=gate,
        risk_band=band,
        risk_score=round(risk, 4),
        fighting_request_blocked=fighting_blocked,
        guardians_called=len(selected),
        guardians=[g.to_dict() for g in selected],
        swarm_plan=swarm_plan,
        safe_abilities=[
            'call nearby ACADIAR guardian subsystems',
            'coordinate defensive ring simulation',
            'create evacuation or rescue corridor plan',
            'activate privacy and evidence receipts',
            'escalate to lockdown if fight/weapon/pursuit intent appears',
            'run training scenario without real-world force',
        ],
        blocked_capabilities=list(BLOCKED_CAPABILITIES),
        notes=[
            'This is inspired by a fictional titan-call ability but implemented as nonviolent ACADIAR subsystem coordination.',
            'No people, drones, robots, devices, or real entities are commanded to fight.',
            'Fight wording is converted into defensive support, evacuation, and lockdown.',
        ],
    )


def eren_titan_call_safe_demo() -> TitanCallAssessment:
    return assess_titan_call(TitanCallRequest(mode=TitanCallMode.DEFENSIVE_RING, nearby_units=12, threat_level=3, requested_to_fight=True))
