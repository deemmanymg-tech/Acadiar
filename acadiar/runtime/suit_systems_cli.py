from __future__ import annotations

import argparse
import json

from .suit_systems import SuitMode, activate_mode, build_suit_state


def main(argv=None) -> int:
    p = argparse.ArgumentParser(description='ACADIAR active suit systems simulator.')
    p.add_argument('--mode', default=SuitMode.ASSIST.value, choices=[m.value for m in SuitMode])
    p.add_argument('--activate', action='store_true')
    args = p.parse_args(argv)
    data = activate_mode(args.mode) if args.activate else build_suit_state(args.mode).to_dict()
    print(json.dumps(data, indent=2, sort_keys=True))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
