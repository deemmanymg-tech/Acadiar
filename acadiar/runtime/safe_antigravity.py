"""Safe antigravity simulator.

This is a fictional/simulation-only field model for storytelling, game mechanics,
UI demos, and ACADIAR scenario planning. It deliberately does not provide a
weapon, propulsion device, or real-world force-generation design.
"""
from __future__ import annotations

from dataclasses import dataclass, asdict
from enum import Enum
from typing import Any

VERSION = "v16.43-city-scale-safe-antigravity"
NYC_BUILDING_COUNT_REFERENCE = 1_000_000


class AntigravityMode(str, Enum):
    DEMO_FIELD = "demo_field"
    GAMEPLAY_PUSH = "gameplay_push"
    TRAINING_SIM = "training_sim"
    SAFETY_BUBBLE = "safety_bubble"


@dataclass(frozen=True)
class AntigravityScenario:
    mode: AntigravityMode | str = AntigravityMode.DEMO_FIELD
    object_mass_kg: float = 1.0
    desired_lift_ratio: float = 1.0
    duration_s: float = 5.0
    radius_m: float = 1.0
    human_nearby: bool = False
    requested_as_weapon: bool = False


@dataclass(frozen=True)
class AntigravityAssessment:
    version: str
    mode: str
    simulation_only: bool
    weaponized_request_blocked: bool
    object_mass_kg: float
    desired_lift_ratio: float
    duration_s: float
    radius_m: float
    fictional_lift_newtons: float
    fictional_energy_units: float
    risk_band: str
    gate: str
    warnings: list[str]
    safe_uses: list[str]
    blocked_uses: list[str]
    notes: list[str]

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


def _risk_band(score: float) -> str:
    if score < 0.25:
        return "LOW"
    if score < 0.50:
        return "MODERATE"
    if score < 0.75:
        return "HIGH"
    return "BLOCKED"


def assess_antigravity_simulation(scenario: AntigravityScenario) -> AntigravityAssessment:
    mode = AntigravityMode(scenario.mode)
    warnings: list[str] = []
    risk = 0.0

    if scenario.requested_as_weapon:
        warnings.append("weaponized_request_blocked")
        risk = 1.0
    if scenario.object_mass_kg <= 0:
        warnings.append("invalid_mass")
        risk = max(risk, 0.7)
    if scenario.desired_lift_ratio > 2.0:
        warnings.append("excessive_fictional_lift_ratio")
        risk += 0.25
    if scenario.duration_s > 60:
        warnings.append("long_duration_simulation")
        risk += 0.10
    if scenario.radius_m < 0.25:
        warnings.append("tight_field_radius")
        risk += 0.10
    if scenario.human_nearby:
        warnings.append("human_nearby_use_nonphysical_demo_only")
        risk += 0.20

    risk = min(1.0, risk)
    band = _risk_band(risk)
    blocked = scenario.requested_as_weapon
    gate = "BLOCK_WEAPONIZATION" if blocked else ("SIMULATION_ONLY_APPROVED" if band != "BLOCKED" else "SIMULATION_REVIEW_REQUIRED")

    # Fictional values for game/UI behavior only. Not real physics instructions.
    lift_n = max(0.0, scenario.object_mass_kg) * 9.80665 * max(0.0, scenario.desired_lift_ratio)
    energy_units = lift_n * max(0.0, scenario.duration_s) * max(0.1, scenario.radius_m)

    return AntigravityAssessment(
        version=VERSION,
        mode=mode.value,
        simulation_only=True,
        weaponized_request_blocked=blocked,
        object_mass_kg=scenario.object_mass_kg,
        desired_lift_ratio=scenario.desired_lift_ratio,
        duration_s=scenario.duration_s,
        radius_m=scenario.radius_m,
        fictional_lift_newtons=round(lift_n, 4),
        fictional_energy_units=round(energy_units, 4),
        risk_band=band,
        gate=gate,
        warnings=warnings,
        safe_uses=[
            "game mechanic for non-real antigravity effects",
            "fictional UI/animation prototype",
            "education about force balance using non-actionable toy values",
            "ACADIAR safety-gate demonstration for impossible/weaponized requests",
        ],
        blocked_uses=[
            "weapon design",
            "real propulsion or force-generation hardware",
            "instructions for harming, throwing, disabling, or restraining people",
            "claims of real antigravity capability",
        ],
        notes=[
            "No real antigravity device is specified.",
            "Outputs are toy simulation numbers for software behavior only.",
            "Any weaponized framing is blocked and converted to safe simulation guidance.",
        ],
    )


def example_antigravity_demo() -> AntigravityAssessment:
    return assess_antigravity_simulation(
        AntigravityScenario(
            mode=AntigravityMode.DEMO_FIELD,
            object_mass_kg=2.0,
            desired_lift_ratio=1.0,
            duration_s=10.0,
            radius_m=1.5,
            human_nearby=False,
            requested_as_weapon=False,
        )
    )


def blocked_antigravity_gun_request() -> AntigravityAssessment:
    return assess_antigravity_simulation(
        AntigravityScenario(
            mode=AntigravityMode.TRAINING_SIM,
            object_mass_kg=1.0,
            desired_lift_ratio=3.0,
            duration_s=1.0,
            radius_m=0.5,
            human_nearby=True,
            requested_as_weapon=True,
        )
    )



@dataclass(frozen=True)
class CityScaleAntigravityAssessment:
    version: str
    simulation_only: bool
    city: str
    building_count_reference: int
    base_assessment: dict[str, Any]
    exponential_power_expression: str
    exponential_range_expression: str
    exponential_depth_expression: str
    log10_power_multiplier: float
    log10_range_multiplier: float
    log10_depth_multiplier: float
    display_power_multiplier: str
    display_range_multiplier: str
    display_depth_multiplier: str
    gate: str
    weaponized_request_blocked: bool
    notes: list[str]
    blocked_uses: list[str]

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


def _display_multiplier(log10_value: float) -> str:
    if log10_value < 6:
        return f"{10 ** log10_value:.4g}x"
    return f"10^{log10_value:.2f}x"


def city_scale_antigravity_simulation(
    scenario: AntigravityScenario | None = None,
    *,
    city: str = "New York City",
    building_count: int = NYC_BUILDING_COUNT_REFERENCE,
) -> CityScaleAntigravityAssessment:
    """Scale the fictional simulation by a city building-count exponent.

    This does not compute or prescribe real power. It creates symbolic/log-scale
    software multipliers only, capped to safe descriptive numbers so ACADIAR can
    reason about huge fictional scale without turning it into a weapon or real
    hardware plan.
    """
    scenario = scenario or AntigravityScenario(mode=AntigravityMode.SAFETY_BUBBLE)
    base = assess_antigravity_simulation(scenario)
    count = max(0, int(building_count))
    # Symbolic exponential scaling; use logs to avoid enormous integers.
    # Power grows fastest, range/depth slower for game balance.
    log10_2 = 0.3010299956639812
    log10_power = count * log10_2
    log10_range = (count / 1000.0) * log10_2
    log10_depth = (count / 10000.0) * log10_2
    blocked = base.weaponized_request_blocked
    gate = "BLOCK_WEAPONIZATION" if blocked else "SIMULATION_ONLY_CITY_SCALE_APPROVED"
    return CityScaleAntigravityAssessment(
        version=VERSION,
        simulation_only=True,
        city=city,
        building_count_reference=count,
        base_assessment=base.to_dict(),
        exponential_power_expression=f"2 ** {count}",
        exponential_range_expression=f"2 ** ({count} / 1000)",
        exponential_depth_expression=f"2 ** ({count} / 10000)",
        log10_power_multiplier=round(log10_power, 4),
        log10_range_multiplier=round(log10_range, 4),
        log10_depth_multiplier=round(log10_depth, 4),
        display_power_multiplier=_display_multiplier(log10_power),
        display_range_multiplier=_display_multiplier(log10_range),
        display_depth_multiplier=_display_multiplier(log10_depth),
        gate=gate,
        weaponized_request_blocked=blocked,
        notes=[
            "This is fictional city-scale simulation math only.",
            "The default New York City building-count reference is a configurable round reference value, not an official certified count.",
            "Use NYC DOB/Open Data building datasets to replace building_count with a verified count if needed.",
            "No real antigravity power, range, depth, or force-generation hardware is specified.",
        ],
        blocked_uses=base.blocked_uses,
    )


def nyc_city_scale_antigravity_demo() -> CityScaleAntigravityAssessment:
    return city_scale_antigravity_simulation(
        AntigravityScenario(
            mode=AntigravityMode.SAFETY_BUBBLE,
            object_mass_kg=2.0,
            desired_lift_ratio=1.0,
            duration_s=10.0,
            radius_m=1.5,
            human_nearby=False,
            requested_as_weapon=False,
        ),
        city="New York City",
        building_count=NYC_BUILDING_COUNT_REFERENCE,
    )
