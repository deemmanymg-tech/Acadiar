"""High-altitude vacuum seal simulator.

This module gives ACADIAR a safe engineering *analysis scaffold* for high-altitude
vacuum-seal planning. It is not a certified aerospace design, manufacturing
instruction, or substitute for lab testing. It models pressure differential,
material operating range, compression, and qualitative leakage risk so operators
can reason about scenarios before physical prototyping.
"""
from __future__ import annotations

from dataclasses import dataclass, asdict
from enum import Enum
from math import exp
from typing import Any


VERSION = "v16.41-high-altitude-vacuum-seal"


class SealMaterial(str, Enum):
    SILICONE_VM_Q = "silicone_vmq"
    FLUOROSILICONE_FVMQ = "fluorosilicone_fvmq"
    EPDM = "epdm"
    FKM_VITON = "fkm_viton"
    PTFE_ENERGIZED = "ptfe_energized"


@dataclass(frozen=True)
class MaterialProfile:
    material: SealMaterial
    min_temp_c: float
    max_temp_c: float
    recommended_compression_min: float
    recommended_compression_max: float
    altitude_note: str
    vacuum_note: str


MATERIALS: dict[SealMaterial, MaterialProfile] = {
    SealMaterial.SILICONE_VM_Q: MaterialProfile(
        SealMaterial.SILICONE_VM_Q, -60, 200, 0.18, 0.30,
        "strong cold-flexibility; common for high-altitude environmental seals",
        "good for many low-pressure sealing cases; verify outgassing and compression set",
    ),
    SealMaterial.FLUOROSILICONE_FVMQ: MaterialProfile(
        SealMaterial.FLUOROSILICONE_FVMQ, -55, 175, 0.18, 0.28,
        "better fuel/oil resistance than silicone; still cold-capable",
        "use when hydrocarbon exposure is plausible; verify permeability",
    ),
    SealMaterial.EPDM: MaterialProfile(
        SealMaterial.EPDM, -50, 150, 0.18, 0.30,
        "good weather/ozone resistance; avoid fuel/oil exposure",
        "usable for many environmental seals; validate vacuum compatibility",
    ),
    SealMaterial.FKM_VITON: MaterialProfile(
        SealMaterial.FKM_VITON, -20, 200, 0.15, 0.25,
        "excellent chemical/heat resistance but weaker cold flexibility",
        "often good vacuum behavior; cold high-altitude use needs caution",
    ),
    SealMaterial.PTFE_ENERGIZED: MaterialProfile(
        SealMaterial.PTFE_ENERGIZED, -70, 260, 0.08, 0.18,
        "wide temperature range; spring/energizer often needed for contact load",
        "strong vacuum choice when designed correctly; needs precision hardware",
    ),
}


@dataclass(frozen=True)
class SealGeometry:
    groove_depth_mm: float
    seal_cross_section_mm: float
    seal_contact_width_mm: float
    perimeter_mm: float
    surface_finish_ra_um: float = 0.8

    @property
    def compression_ratio(self) -> float:
        if self.seal_cross_section_mm <= 0:
            return 0.0
        squeeze = self.seal_cross_section_mm - self.groove_depth_mm
        return squeeze / self.seal_cross_section_mm


@dataclass(frozen=True)
class SealEnvironment:
    altitude_m: float
    internal_pressure_kpa: float = 101.325
    external_pressure_kpa: float | None = None
    temperature_c: float = -40.0
    vibration_g_rms: float = 0.0
    mission_hours: float = 1.0


@dataclass(frozen=True)
class SealAssessment:
    version: str
    material: str
    altitude_m: float
    internal_pressure_kpa: float
    external_pressure_kpa: float
    delta_pressure_kpa: float
    compression_ratio: float
    contact_area_mm2: float
    estimated_opening_force_n: float
    risk_score: float
    risk_band: str
    passed_simulated_gate: bool
    warnings: list[str]
    recommendations: list[str]
    scenario_usage: list[str]

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


def standard_atmosphere_pressure_kpa(altitude_m: float) -> float:
    """Approximate pressure for 0-32km altitude using simple atmosphere bands."""
    h = max(0.0, float(altitude_m))
    if h <= 11000:
        return 101.325 * (1 - 2.25577e-5 * h) ** 5.25588
    # rough exponential above tropopause; sufficient for qualitative planning
    p11 = 22.632
    return p11 * exp(-(h - 11000) / 6341.62)


def _risk_band(score: float) -> str:
    if score < 0.25:
        return "LOW"
    if score < 0.50:
        return "MODERATE"
    if score < 0.75:
        return "HIGH"
    return "CRITICAL"


def assess_high_altitude_vacuum_seal(
    material: SealMaterial | str,
    geometry: SealGeometry,
    environment: SealEnvironment,
) -> SealAssessment:
    mat = SealMaterial(material)
    profile = MATERIALS[mat]
    external = environment.external_pressure_kpa
    if external is None:
        external = standard_atmosphere_pressure_kpa(environment.altitude_m)
    delta = max(0.0, environment.internal_pressure_kpa - external)
    compression = geometry.compression_ratio
    contact_area = max(0.0, geometry.seal_contact_width_mm * geometry.perimeter_mm)
    # Pressure kPa == N per 1000 mm^2. Opening force is a planning estimate.
    opening_force = delta * contact_area / 1000.0

    warnings: list[str] = []
    recommendations: list[str] = []

    risk = 0.0
    if environment.temperature_c < profile.min_temp_c or environment.temperature_c > profile.max_temp_c:
        risk += 0.35
        warnings.append("temperature_outside_material_profile")
        recommendations.append("choose a material with a verified operating range for the mission temperature")
    if compression < profile.recommended_compression_min:
        risk += 0.25
        warnings.append("under_compressed_seal")
        recommendations.append("increase squeeze/contact load or use an energized seal design")
    if compression > profile.recommended_compression_max:
        risk += 0.20
        warnings.append("over_compressed_seal")
        recommendations.append("reduce squeeze to avoid compression set, extrusion, or early wear")
    if geometry.surface_finish_ra_um > 1.6:
        risk += 0.15
        warnings.append("rough_surface_finish")
        recommendations.append("improve mating-surface finish and inspect scratches/parting lines")
    if delta > 85:
        risk += 0.10
        warnings.append("large_pressure_differential")
        recommendations.append("verify retention, gland fill, extrusion gap, and burst/implosion margins")
    if environment.vibration_g_rms > 6:
        risk += 0.10
        warnings.append("high_vibration_environment")
        recommendations.append("run vibration + thermal-cycle leak testing with the final hardware stack")
    if environment.mission_hours > 24:
        risk += 0.10
        warnings.append("long_duration_mission")
        recommendations.append("validate compression set, creep, outgassing, and leak rate over duration")
    if mat == SealMaterial.FKM_VITON and environment.temperature_c < -20:
        risk += 0.20
        warnings.append("fkm_cold_flexibility_risk")
    if mat == SealMaterial.PTFE_ENERGIZED and compression < 0.10:
        risk += 0.10
        warnings.append("ptfe_needs_energizer_contact_load")

    risk = min(1.0, risk)
    band = _risk_band(risk)
    if not recommendations:
        recommendations.extend([
            "prototype with witness marks to confirm even compression",
            "perform leak test across thermal, vibration, and pressure cycles",
            "document seal lot, material certificate, and inspection record",
        ])

    scenario_usage = [
        "high-altitude electronics enclosure pressure retention",
        "balloon / UAV payload environmental seal planning",
        "vacuum chamber pre-check for a gasket or O-ring gland concept",
        "release-gate evidence item before physical prototype testing",
    ]

    return SealAssessment(
        version=VERSION,
        material=mat.value,
        altitude_m=environment.altitude_m,
        internal_pressure_kpa=environment.internal_pressure_kpa,
        external_pressure_kpa=round(external, 4),
        delta_pressure_kpa=round(delta, 4),
        compression_ratio=round(compression, 4),
        contact_area_mm2=round(contact_area, 4),
        estimated_opening_force_n=round(opening_force, 4),
        risk_score=round(risk, 4),
        risk_band=band,
        passed_simulated_gate=band in {"LOW", "MODERATE"},
        warnings=warnings,
        recommendations=recommendations,
        scenario_usage=scenario_usage,
    )


def example_high_altitude_payload_seal() -> SealAssessment:
    return assess_high_altitude_vacuum_seal(
        SealMaterial.SILICONE_VM_Q,
        SealGeometry(
            groove_depth_mm=2.4,
            seal_cross_section_mm=3.0,
            seal_contact_width_mm=3.2,
            perimeter_mm=420.0,
            surface_finish_ra_um=0.8,
        ),
        SealEnvironment(
            altitude_m=30000,
            internal_pressure_kpa=101.325,
            temperature_c=-45.0,
            vibration_g_rms=3.0,
            mission_hours=4.0,
        ),
    )
