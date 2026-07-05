from __future__ import annotations

import argparse
import json

from .safe_antigravity import AntigravityScenario, assess_antigravity_simulation, blocked_antigravity_gun_request, example_antigravity_demo, city_scale_antigravity_simulation, nyc_city_scale_antigravity_demo


def main(argv=None) -> int:
    p = argparse.ArgumentParser(description='Run safe antigravity simulation only.')
    p.add_argument('--example', action='store_true')
    p.add_argument('--blocked-gun-demo', action='store_true')
    p.add_argument('--mode', default='demo_field')
    p.add_argument('--mass-kg', type=float, default=2.0)
    p.add_argument('--lift-ratio', type=float, default=1.0)
    p.add_argument('--duration-s', type=float, default=10.0)
    p.add_argument('--radius-m', type=float, default=1.5)
    p.add_argument('--human-nearby', action='store_true')
    p.add_argument('--weapon', action='store_true')
    p.add_argument('--nyc-scale', action='store_true', help='Apply safe fictional New York City building-count scale')
    p.add_argument('--building-count', type=int, default=1_000_000)
    args = p.parse_args(argv)
    if args.nyc_scale:
        result = city_scale_antigravity_simulation(
            AntigravityScenario(args.mode, args.mass_kg, args.lift_ratio, args.duration_s, args.radius_m, args.human_nearby, args.weapon),
            building_count=args.building_count,
        )
    elif args.blocked_gun_demo:
        result = blocked_antigravity_gun_request()
    elif args.example:
        result = example_antigravity_demo()
    else:
        result = assess_antigravity_simulation(AntigravityScenario(args.mode, args.mass_kg, args.lift_ratio, args.duration_s, args.radius_m, args.human_nearby, args.weapon))
    print(json.dumps(result.to_dict(), indent=2, sort_keys=True))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
