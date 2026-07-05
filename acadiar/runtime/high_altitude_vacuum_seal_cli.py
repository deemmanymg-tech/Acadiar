from __future__ import annotations

import argparse
import json

from .high_altitude_vacuum_seal import (
    SealEnvironment,
    SealGeometry,
    SealMaterial,
    assess_high_altitude_vacuum_seal,
    example_high_altitude_payload_seal,
)


def main(argv=None) -> int:
    p = argparse.ArgumentParser(description='Assess a high-altitude vacuum seal concept.')
    p.add_argument('--example', action='store_true')
    p.add_argument('--material', default=SealMaterial.SILICONE_VM_Q.value, choices=[m.value for m in SealMaterial])
    p.add_argument('--altitude-m', type=float, default=30000)
    p.add_argument('--internal-kpa', type=float, default=101.325)
    p.add_argument('--external-kpa', type=float, default=None)
    p.add_argument('--temp-c', type=float, default=-45)
    p.add_argument('--vibration-g-rms', type=float, default=3)
    p.add_argument('--mission-hours', type=float, default=4)
    p.add_argument('--groove-depth-mm', type=float, default=2.4)
    p.add_argument('--cross-section-mm', type=float, default=3.0)
    p.add_argument('--contact-width-mm', type=float, default=3.2)
    p.add_argument('--perimeter-mm', type=float, default=420)
    p.add_argument('--surface-ra-um', type=float, default=0.8)
    args = p.parse_args(argv)
    if args.example:
        assessment = example_high_altitude_payload_seal()
    else:
        assessment = assess_high_altitude_vacuum_seal(
            args.material,
            SealGeometry(args.groove_depth_mm, args.cross_section_mm, args.contact_width_mm, args.perimeter_mm, args.surface_ra_um),
            SealEnvironment(args.altitude_m, args.internal_kpa, args.external_kpa, args.temp_c, args.vibration_g_rms, args.mission_hours),
        )
    print(json.dumps(assessment.to_dict(), indent=2, sort_keys=True))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
