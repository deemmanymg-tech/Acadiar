from __future__ import annotations

import argparse
import json

from .program_vicinity_voice import program_vicinity_scan


def main(argv=None) -> int:
    p = argparse.ArgumentParser(description='ACADIAR program-vicinity voice scan.')
    p.add_argument('--no-processes', action='store_true')
    p.add_argument('--no-path', action='store_true')
    p.add_argument('--no-acadiar', action='store_true')
    p.add_argument('--voice-only', action='store_true')
    args = p.parse_args(argv)
    report = program_vicinity_scan(
        include_processes=not args.no_processes,
        include_path=not args.no_path,
        include_acadiar=not args.no_acadiar,
    )
    if args.voice_only:
        print(report.voice_summary)
    else:
        print(json.dumps(report.to_dict(), indent=2, sort_keys=True))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
