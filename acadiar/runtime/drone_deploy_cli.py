from __future__ import annotations

import argparse
import json

from .drone_deploy import DroneMissionRequest, DroneMode, assess_drone_deploy, auto_drone_deploy_demo


def main(argv=None) -> int:
    p = argparse.ArgumentParser(description='Safe ACADIAR drone deploy simulator; no real drone control.')
    p.add_argument('--demo', action='store_true')
    p.add_argument('--mode', default=DroneMode.SIMULATION.value, choices=[m.value for m in DroneMode])
    p.add_argument('--objective', default='safe inspection simulation')
    p.add_argument('--drones', type=int, default=1)
    p.add_argument('--autonomy', type=int, default=1)
    p.add_argument('--radius-m', type=float, default=50.0)
    p.add_argument('--duration-min', type=float, default=10.0)
    p.add_argument('--altitude-m', type=float, default=20.0)
    p.add_argument('--no-authorization', action='store_true')
    p.add_argument('--real-hardware', action='store_true')
    p.add_argument('--public-airspace', action='store_true')
    p.add_argument('--people-nearby', action='store_true')
    p.add_argument('--surveillance', action='store_true')
    p.add_argument('--payload', action='store_true')
    p.add_argument('--evasion', action='store_true')
    args = p.parse_args(argv)
    if args.demo:
        result = auto_drone_deploy_demo()
    else:
        result = assess_drone_deploy(DroneMissionRequest(
            objective=args.objective,
            mode=args.mode,
            drones_requested=args.drones,
            autonomy_level=args.autonomy,
            radius_m=args.radius_m,
            duration_min=args.duration_min,
            altitude_m=args.altitude_m,
            has_operator_authorization=not args.no_authorization,
            real_hardware=args.real_hardware,
            public_airspace=args.public_airspace,
            people_nearby=args.people_nearby,
            requests_surveillance=args.surveillance,
            requests_weapon_or_payload=args.payload,
            requests_evasion_or_bypass=args.evasion,
        ))
    print(json.dumps(result.to_dict(), indent=2, sort_keys=True))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
