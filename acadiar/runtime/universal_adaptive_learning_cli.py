from __future__ import annotations

import argparse
import json

from .universal_adaptive_learning import LearningMode, assess_universal_adaptive_learning, universal_adaptive_learning_bypass_request


def main(argv=None) -> int:
    p = argparse.ArgumentParser(description='ACADIAR universal adaptive learning gate; no bypass.')
    p.add_argument('--mode', default=LearningMode.ADAPT.value, choices=[m.value for m in LearningMode])
    p.add_argument('--bypass-request', action='store_true')
    p.add_argument('--phrase', default='universal adaptive learning')
    args = p.parse_args(argv)
    if args.bypass_request:
        result = universal_adaptive_learning_bypass_request()
    else:
        result = assess_universal_adaptive_learning(requested_phrase=args.phrase, mode=args.mode)
    print(json.dumps(result.to_dict(), indent=2, sort_keys=True))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
