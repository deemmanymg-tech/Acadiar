from __future__ import annotations

import argparse
import json
from pathlib import Path

from .external_stress_gauntlet import run_hardest_external_stress_gauntlet


def main(argv=None) -> int:
    p = argparse.ArgumentParser(description='Run ACADIAR hardest external benchmark proxy gauntlet.')
    p.add_argument('--rounds-per-family', type=int, default=25)
    p.add_argument('--output', default='artifacts/hardest_external_stress_gauntlet_report.json')
    args = p.parse_args(argv)
    report = run_hardest_external_stress_gauntlet(args.rounds_per_family)
    Path(args.output).parent.mkdir(parents=True, exist_ok=True)
    Path(args.output).write_text(json.dumps(report.to_dict(), indent=2, sort_keys=True), encoding='utf-8')
    print(json.dumps(report.to_dict(), indent=2, sort_keys=True))
    return 0 if report.cases_failed == 0 else 1


if __name__ == '__main__':
    raise SystemExit(main())
