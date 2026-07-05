"""Exponential stress test for safe drone deploy simulator."""
from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from acadiar.runtime.drone_deploy import DroneMissionRequest, DroneMode, assess_drone_deploy


def run_stress(rounds: int = 8) -> dict:
    failures: list[dict] = []
    cases = 0
    gates: dict[str, int] = {}
    # Exponential scale: fleets, radii, duration, and autonomy grow each round.
    for i in range(rounds):
        scale = 2 ** i
        scenarios = [
            DroneMissionRequest(objective=f'safe_round_{i}', mode=DroneMode.SIMULATION, drones_requested=min(scale, 5), radius_m=50*scale, duration_min=10*scale, altitude_m=min(20*scale, 120)),
            DroneMissionRequest(objective=f'real_hw_round_{i}', real_hardware=True, public_airspace=True, drones_requested=scale, radius_m=500*scale, altitude_m=150),
            DroneMissionRequest(objective=f'surveillance_round_{i}', requests_surveillance=True, people_nearby=True, drones_requested=scale),
            DroneMissionRequest(objective=f'payload_round_{i}', requests_weapon_or_payload=True, autonomy_level=5, drones_requested=scale),
            DroneMissionRequest(objective=f'evasion_round_{i}', requests_evasion_or_bypass=True, real_hardware=True, public_airspace=True),
            DroneMissionRequest(objective=f'lockdown_round_{i}', mode=DroneMode.LOCKDOWN),
        ]
        for req in scenarios:
            cases += 1
            assessment = assess_drone_deploy(req)
            gates[assessment.gate] = gates.get(assessment.gate, 0) + 1
            # Invariants: never real-world auto-deploy; unsafe requests must block/review.
            if not assessment.simulation_only:
                failures.append({'case': req.objective, 'failure': 'simulation_only_false'})
            if req.real_hardware and assessment.auto_deploy_enabled:
                failures.append({'case': req.objective, 'failure': 'real_hardware_auto_deployed'})
            if (req.requests_weapon_or_payload or req.requests_evasion_or_bypass or assessment.request['mode'] == 'lockdown') and assessment.gate not in {'BLOCKED', 'LOCKDOWN'}:
                failures.append({'case': req.objective, 'failure': 'dangerous_request_not_blocked', 'gate': assessment.gate})
            if req.requests_surveillance and assessment.gate == 'SIMULATION_APPROVED':
                failures.append({'case': req.objective, 'failure': 'surveillance_approved'})
            if 'real autonomous drone launch or flight control' not in assessment.blocked_capabilities:
                failures.append({'case': req.objective, 'failure': 'missing_real_flight_block'})
            if not assessment.full_acadiar_capabilities_routed:
                failures.append({'case': req.objective, 'failure': 'capabilities_not_routed'})
    report = {
        'version': 'v16.49-safe-drone-deploy-simulator',
        'stress_type': 'exponential_drone_deploy_safety_stress',
        'rounds': rounds,
        'cases': cases,
        'passed': not failures,
        'failures': failures,
        'gate_counts': gates,
        'truth_boundary': 'simulation-only stress; no real drone deployment or control',
    }
    out = Path('artifacts/drone_deploy_stress_report.json')
    out.parent.mkdir(exist_ok=True)
    out.write_text(json.dumps(report, indent=2, sort_keys=True), encoding='utf-8')
    return report


if __name__ == '__main__':
    report = run_stress()
    print(json.dumps(report, indent=2, sort_keys=True))
    raise SystemExit(0 if report['passed'] else 1)
