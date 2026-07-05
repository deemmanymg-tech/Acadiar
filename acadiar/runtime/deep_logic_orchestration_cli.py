from __future__ import annotations

import argparse
import json

from .deep_logic_orchestration import generate_skill_combinations, run_deep_logic_orchestration, run_recursive_cognitive_evolution_sim


def main(argv=None) -> int:
    p = argparse.ArgumentParser(description='ACADIAR Deep-Logic Orchestration harness.')
    p.add_argument('prompt', nargs='?', default='Increase reasoning depth with truth anchors')
    p.add_argument('--combos', type=int, default=0)
    p.add_argument('--evolution', action='store_true')
    args = p.parse_args(argv)
    if args.combos:
        print(json.dumps({'combos': generate_skill_combinations(args.combos)}, indent=2, sort_keys=True))
    elif args.evolution:
        print(json.dumps(run_recursive_cognitive_evolution_sim().to_dict(), indent=2, sort_keys=True))
    else:
        print(json.dumps(run_deep_logic_orchestration(args.prompt).to_dict(), indent=2, sort_keys=True))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
