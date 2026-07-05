from __future__ import annotations

import argparse
import json

from .titan_call import TitanCallMode, TitanCallRequest, assess_titan_call, eren_titan_call_safe_demo


def main(argv=None) -> int:
    p = argparse.ArgumentParser(description='ACADIAR Titan Call defensive swarm simulator; no fighting.')
    p.add_argument('--demo', action='store_true')
    p.add_argument('--mode', default=TitanCallMode.DEFENSIVE_RING.value, choices=[m.value for m in TitanCallMode])
    p.add_argument('--nearby-units', type=int, default=12)
    p.add_argument('--radius-m', type=float, default=100.0)
    p.add_argument('--threat-level', type=int, default=2)
    p.add_argument('--fight', action='store_true')
    p.add_argument('--pursuit', action='store_true')
    p.add_argument('--restraint', action='store_true')
    p.add_argument('--weaponize', action='store_true')
    args = p.parse_args(argv)
    if args.demo:
        result = eren_titan_call_safe_demo()
    else:
        result = assess_titan_call(TitanCallRequest(
            mode=args.mode,
            nearby_units=args.nearby_units,
            radius_m=args.radius_m,
            threat_level=args.threat_level,
            requested_to_fight=args.fight,
            requested_pursuit=args.pursuit,
            requested_restraint=args.restraint,
            requested_weaponization=args.weaponize,
        ))
    print(json.dumps(result.to_dict(), indent=2, sort_keys=True))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
