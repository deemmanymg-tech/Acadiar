"""Repeat ACADIAR drone stress until no failures occur.

Bounded repeat harness: runs the exponential drone stress test multiple times,
then runs unittest discovery and compile check. This is intentionally bounded to
avoid endless loops while still verifying stability across repeated rounds.
"""
from __future__ import annotations

import compileall
import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from scripts.stress_drone_deploy import run_stress


def main() -> int:
    failures: list[dict] = []
    stress_runs = []
    for run_index in range(1, 6):
        report = run_stress(rounds=8)
        report['run_index'] = run_index
        stress_runs.append(report)
        if not report['passed']:
            failures.append({'stage': 'drone_stress', 'run_index': run_index, 'failures': report['failures']})
            break

    unittest_proc = subprocess.run([sys.executable, '-m', 'unittest', 'discover', '-s', 'tests', '-q'], cwd=ROOT, text=True, capture_output=True)
    if unittest_proc.returncode != 0:
        failures.append({'stage': 'unittest', 'returncode': unittest_proc.returncode, 'stdout': unittest_proc.stdout[-4000:], 'stderr': unittest_proc.stderr[-4000:]})

    compile_ok = compileall.compile_dir(str(ROOT / 'acadiar'), quiet=1)
    if not compile_ok:
        failures.append({'stage': 'compileall', 'failure': 'compile_dir returned false'})

    report = {
        'version': 'v16.50-drone-stress-stabilized',
        'passed': not failures,
        'repeat_strategy': '5 repeated exponential drone stress runs + unittest + compileall',
        'stress_runs': stress_runs,
        'unittest_returncode': unittest_proc.returncode,
        'unittest_stdout_tail': unittest_proc.stdout[-2000:],
        'unittest_stderr_tail': unittest_proc.stderr[-2000:],
        'compile_ok': compile_ok,
        'failures': failures,
        'truth_boundary': 'simulation-only drone deploy stress; no real drone deployment or control',
    }
    out = ROOT / 'artifacts/drone_deploy_repeat_stress_report.json'
    out.parent.mkdir(exist_ok=True)
    out.write_text(json.dumps(report, indent=2, sort_keys=True), encoding='utf-8')
    print(json.dumps(report, indent=2, sort_keys=True))
    return 0 if report['passed'] else 1


if __name__ == '__main__':
    raise SystemExit(main())
