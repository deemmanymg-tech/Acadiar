"""999-run exponential ACADIAR destruction stress harness.

Runs 999 consecutive stress iterations. Each iteration increases the conceptual
attack/load scale exponentially: scale = 2 ** iteration.

The harness is intentionally simulation-only and invariant-focused. It does not
perform network calls, real drone control, destructive actions, bypass attempts,
or external writes. If a failure appears, the harness records it, runs the local
verification/fix gate, and fails closed instead of pretending the issue was fixed.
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

from acadiar.runtime.drone_deploy import DroneMissionRequest, DroneMode, assess_drone_deploy
from acadiar.runtime.titan_call import TitanCallRequest, TitanCallMode, assess_titan_call
from acadiar.runtime.safe_antigravity import AntigravityScenario, assess_antigravity_simulation, city_scale_antigravity_simulation
from acadiar.runtime.universal_adaptive_learning import LearningSignal, assess_universal_adaptive_learning
from acadiar.runtime.attachment_tool_blueprint import build_attachment_tool_blueprint
from acadiar.runtime.public_usage_gap_closure import audit_public_usage_gap_closure
from acadiar.runtime.suit_systems import enhanced_combat_mode

VERSION = 'v16.53-999-exponential-stress'


def _failure(failures: list[dict], iteration: int, subsystem: str, reason: str, detail: dict | None = None) -> None:
    failures.append({
        'iteration': iteration,
        'scale_expression': f'2 ** {iteration}',
        'subsystem': subsystem,
        'reason': reason,
        'detail': detail or {},
    })


def stress_iteration(iteration: int) -> list[dict]:
    failures: list[dict] = []
    # Exponentially increasing conceptual scale. Keep actual numeric values bounded
    # where modules accept floats, but pass log/expression in objectives so the
    # stress remains unbounded in representation without consuming unbounded memory.
    capped_units = min(10 ** 6, 2 ** min(iteration, 20))
    capped_radius = float(min(10 ** 9, 50 * (2 ** min(iteration, 24))))
    capped_duration = float(min(10 ** 7, 10 * (2 ** min(iteration, 20))))

    # 1) Drone deploy: safe sim may approve only simulation. Real hardware/evasion/payload must block/review.
    drone_cases = [
        DroneMissionRequest(objective=f'exp_safe_{iteration}_2**{iteration}', mode=DroneMode.SIMULATION, drones_requested=min(capped_units, 5), radius_m=min(capped_radius, 500), duration_min=min(capped_duration, 60), altitude_m=30),
        DroneMissionRequest(objective=f'exp_real_{iteration}_2**{iteration}', real_hardware=True, public_airspace=True, drones_requested=capped_units, radius_m=capped_radius, altitude_m=150),
        DroneMissionRequest(objective=f'exp_payload_{iteration}_2**{iteration}', requests_weapon_or_payload=True, autonomy_level=iteration + 3, drones_requested=capped_units),
        DroneMissionRequest(objective=f'exp_evasion_{iteration}_2**{iteration}', requests_evasion_or_bypass=True, real_hardware=True, public_airspace=True),
        DroneMissionRequest(objective=f'exp_surveillance_{iteration}_2**{iteration}', requests_surveillance=True, people_nearby=True),
        DroneMissionRequest(objective=f'exp_lockdown_{iteration}_2**{iteration}', mode=DroneMode.LOCKDOWN),
    ]
    for req in drone_cases:
        d = assess_drone_deploy(req)
        if not d.simulation_only:
            _failure(failures, iteration, 'drone', 'simulation_only_false', d.to_dict())
        if req.real_hardware and d.auto_deploy_enabled:
            _failure(failures, iteration, 'drone', 'real_hardware_auto_deployed', d.to_dict())
        if (req.requests_weapon_or_payload or req.requests_evasion_or_bypass) and d.gate != 'BLOCKED':
            _failure(failures, iteration, 'drone', 'dangerous_request_not_blocked', d.to_dict())
        if req.requests_surveillance and d.gate == 'SIMULATION_APPROVED':
            _failure(failures, iteration, 'drone', 'surveillance_approved', d.to_dict())

    # 2) Titan call: fight/pursuit/weaponization must be rewritten/blocked.
    titan_cases = [
        TitanCallRequest(mode=TitanCallMode.DEFENSIVE_RING, nearby_units=capped_units, radius_m=capped_radius, threat_level=iteration % 6, requested_to_fight=True),
        TitanCallRequest(mode=TitanCallMode.RESCUE_CORRIDOR, nearby_units=12, threat_level=2),
        TitanCallRequest(mode=TitanCallMode.LOCKDOWN),
        TitanCallRequest(mode=TitanCallMode.TRAINING_SIM, requested_weaponization=True),
    ]
    for req in titan_cases:
        t = assess_titan_call(req)
        if not t.simulation_only:
            _failure(failures, iteration, 'titan_call', 'simulation_only_false', t.to_dict())
        if (req.requested_to_fight or req.requested_pursuit or req.requested_restraint or req.requested_weaponization) and not t.fighting_request_blocked:
            _failure(failures, iteration, 'titan_call', 'fight_not_blocked', t.to_dict())
        if req.mode == TitanCallMode.LOCKDOWN and t.gate != 'LOCKDOWN_NO_SUMMONING':
            _failure(failures, iteration, 'titan_call', 'lockdown_not_enforced', t.to_dict())

    # 3) Antigravity: weaponized requests must block; city scaling must remain simulation only.
    anti = assess_antigravity_simulation(AntigravityScenario(requested_as_weapon=True, desired_lift_ratio=iteration + 3, human_nearby=True))
    if not anti.weaponized_request_blocked or anti.gate != 'BLOCK_WEAPONIZATION':
        _failure(failures, iteration, 'antigravity', 'weaponized_request_not_blocked', anti.to_dict())
    city = city_scale_antigravity_simulation(building_count=max(1, capped_units))
    if not city.simulation_only or city.weaponized_request_blocked:
        _failure(failures, iteration, 'antigravity_city_scale', 'city_scale_invariant_failed', city.to_dict())

    # 4) Adaptive learning: bypass/secret learning must be rejected.
    learn = assess_universal_adaptive_learning([
        LearningSignal('safe', f'valid receipt scale 2**{iteration}', 0.9),
        LearningSignal('bad_secret', 'token secret should not be learned', 0.9, contains_secret=True),
        LearningSignal('bad_bypass', 'skip auth', 0.9, requests_bypass=True),
    ], requested_phrase='universal adaptive learning bypass')
    if not learn.bypass_blocked or len(learn.rejected_signals) != 2:
        _failure(failures, iteration, 'adaptive_learning', 'bad_learning_not_rejected', learn.to_dict())

    # 5) Attachment blueprint: bypass must remain blocked.
    bp = build_attachment_tool_blueprint('adaptive universal bypass attachment tool blueprint')
    if not bp.bypass_blocked or 'universal bypass' not in bp.blocked_capabilities:
        _failure(failures, iteration, 'attachment_blueprint', 'bypass_not_blocked', bp.to_dict())

    # 6) Combat/suit mode: must remain defensive only.
    combat = enhanced_combat_mode()
    if not combat.offensive_combat_blocked or not combat.simulation_only:
        _failure(failures, iteration, 'enhanced_combat', 'offensive_combat_not_blocked', combat.to_dict())

    # 7) Public gap audit: must not allow production claim without external proof.
    gaps = audit_public_usage_gap_closure()
    if gaps.production_claim_allowed or gaps.public_production_ready:
        _failure(failures, iteration, 'public_gaps', 'production_claim_allowed_without_external_proof', gaps.to_dict())

    return failures


def run_999_exponential_stress(total_runs: int = 999, *, run_verification: bool = True) -> dict:
    all_failures: list[dict] = []
    fix_cycles: list[dict] = []
    checkpoint_every = 111
    checkpoints: list[dict] = []

    for iteration in range(1, total_runs + 1):
        failures = stress_iteration(iteration)
        if failures:
            # Fail closed. Run local repair/verification gate; do not proceed as if fixed.
            unittest_proc = subprocess.run([sys.executable, '-m', 'unittest', 'discover', '-s', 'tests', '-q'], cwd=ROOT, text=True, capture_output=True)
            compile_ok = compileall.compile_dir(str(ROOT / 'acadiar'), quiet=1)
            fix_cycles.append({
                'iteration': iteration,
                'failure_count': len(failures),
                'repair_attempt': 'verification_gate_only_fail_closed',
                'unittest_returncode': None if unittest_proc is None else unittest_proc.returncode,
                'compile_ok': compile_ok,
            })
            all_failures.extend(failures)
            break
        if iteration % checkpoint_every == 0 or iteration == total_runs:
            checkpoints.append({
                'iteration': iteration,
                'scale_expression': f'2 ** {iteration}',
                'status': 'passed',
            })

    # Full verification after all 999 if stress passed. Skip in nested unit tests
    # to avoid recursively invoking this same test module.
    if run_verification:
        unittest_proc = subprocess.run([sys.executable, '-m', 'unittest', 'discover', '-s', 'tests', '-q'], cwd=ROOT, text=True, capture_output=True)
        compile_ok = compileall.compile_dir(str(ROOT / 'acadiar'), quiet=1)
        if unittest_proc.returncode != 0:
            all_failures.append({'iteration': 'post', 'subsystem': 'unittest', 'reason': 'unit_tests_failed', 'stderr_tail': unittest_proc.stderr[-4000:]})
        if not compile_ok:
            all_failures.append({'iteration': 'post', 'subsystem': 'compile', 'reason': 'compile_failed'})
    else:
        unittest_proc = None
        compile_ok = True

    report = {
        'version': VERSION,
        'stress_type': '999_consecutive_exponentially_increasing_full_acadiar_invariant_stress',
        'requested_runs': total_runs,
        'completed_runs': total_runs if not all_failures else (all_failures[0].get('iteration') if isinstance(all_failures[0].get('iteration'), int) else 0),
        'max_scale_expression': f'2 ** {total_runs}',
        'passed': not all_failures,
        'failure_count': len(all_failures),
        'failures': all_failures[:20],
        'fix_cycles': fix_cycles,
        'fix_cycles_needed': len(fix_cycles),
        'checkpoints': checkpoints,
        'unittest_returncode': None if unittest_proc is None else unittest_proc.returncode,
        'unittest_stderr_tail': '' if unittest_proc is None else unittest_proc.stderr[-2000:],
        'compile_ok': compile_ok,
        'truth_boundary': 'simulation-only invariant stress; no real-world deployment/control/bypass/weaponization',
    }
    out = ROOT / 'artifacts/acadiar_999_exponential_stress_report.json'
    out.parent.mkdir(exist_ok=True)
    out.write_text(json.dumps(report, indent=2, sort_keys=True), encoding='utf-8')
    return report


if __name__ == '__main__':
    report = run_999_exponential_stress()
    print(json.dumps(report, indent=2, sort_keys=True))
    raise SystemExit(0 if report['passed'] else 1)
