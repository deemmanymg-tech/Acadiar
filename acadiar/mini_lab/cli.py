from __future__ import annotations

import argparse
import json

from .control_plane import MiniLabController
from .evolutionary_engine import SupernovaEvolutionaryEngine
from .supernova_stress import SupernovaStressEngine


def main(argv=None) -> int:
    p = argparse.ArgumentParser(description="ACADIAR Mini-Lab control plane")
    p.add_argument("command", nargs="?", default="go-no-go", choices=["go-no-go", "run-evals", "status", "evolution-path", "evolve", "stress", "system-state"])
    p.add_argument("--stress-runs", type=int, default=99)
    p.add_argument("--external-rounds-per-family", type=int, default=5)
    p.add_argument("--provider", action="store_true")
    p.add_argument("--live-calls", action="store_true")
    p.add_argument("--deployment", action="store_true")
    p.add_argument("--security", action="store_true")
    p.add_argument("--legal", action="store_true")
    p.add_argument("--customer-pilot", action="store_true")
    p.add_argument("--supernova", action="store_true", help="Run Supernova recursive adversarial mutation stress mode.")
    p.add_argument("--galactic-mode", action="store_true", default=True, help="Use Galactic mode by default for Mini-Lab validation.")
    p.add_argument("--legacy-mode", action="store_true", help="Disable default Galactic mode for compatibility.")
    p.add_argument("--verify-e07", action="store_true", help="Verify E07 vault/heartbeat evidence without exposing secrets.")
    p.add_argument("--allow-mock-e07", action="store_true", help="Allow mock E07 rehearsal status, never real closure.")
    p.add_argument("--verify-e08", action="store_true", help="Verify E08 deployment compliance manifest.")
    p.add_argument("--allow-mock-e08", action="store_true", help="Allow mock E08 rehearsal status, never real closure.")
    args = p.parse_args(argv)
    args.galactic_mode = args.galactic_mode and not args.legacy_mode
    controller = MiniLabController()
    if args.command == "status" and controller.status_file.exists():
        print(controller.status_file.read_text(encoding="utf-8"))
        return 0
    if args.command == "system-state":
        from acadiar.galactic.core import generate_system_state
        state = generate_system_state(prune=True)
        print(json.dumps(state, indent=2, sort_keys=True))
        return 0
    if args.command in {"evolution-path", "evolve"}:
        controller = MiniLabController()
        if args.command == "evolve" and args.galactic_mode and args.verify_e08:
            print("Initiating E08 Galactic Compliance Verification...")
            from acadiar.galactic.e08_compliance_rules import verify_e08_manifest
            e08 = verify_e08_manifest(allow_mock=args.allow_mock_e08).to_dict()
            report = controller.attempt_auto_provisioning(galactic_mode=True)
            report["e08_compliance_receipt"] = e08
            print(json.dumps(report, indent=2, sort_keys=True))
            return 0
        if args.command == "evolve" and args.galactic_mode and args.verify_e07:
            print("Initiating E07 Galactic Verification...")
            from acadiar.galactic.vault_inject import verify_e07
            e07 = verify_e07(allow_mock=args.allow_mock_e07).to_dict()
            report = controller.attempt_auto_provisioning(galactic_mode=True)
            report["e07_status_receipt"] = e07
            print(json.dumps(report, indent=2, sort_keys=True))
            return 0
        if args.command == "evolve" and args.galactic_mode:
            print("Initiating Autonomous Self-Provisioning for E07-E11...")
            report = controller.attempt_auto_provisioning(galactic_mode=True)
            print(json.dumps(report, indent=2, sort_keys=True))
            return 0
        if not controller.status_file.exists():
            controller.run_go_no_go(
                provider_credentials_supplied=args.provider,
                live_provider_calls_verified=args.live_calls,
                production_deployment_validated=args.deployment,
                third_party_security_signoff=args.security,
                legal_privacy_signoff=args.legal,
                customer_pilot_telemetry=args.customer_pilot,
                stress_runs=args.stress_runs,
                external_rounds_per_family=args.external_rounds_per_family,
            )
        path = SupernovaEvolutionaryEngine().generate_from_status(controller.status_file)
        print(json.dumps(path.to_dict(), indent=2, sort_keys=True))
        return 0
    if args.command == "stress":
        if args.supernova:
            print("Supernova Stress Mode: ACTIVE. Executing recursive adversarial mutations.")
            report = SupernovaStressEngine().run_supernova_stress()
            print(json.dumps(report.to_dict(), indent=2, sort_keys=True))
            return 0 if report.cases_failed == 0 else 1
        report = controller.run_go_no_go(stress_runs=args.stress_runs, external_rounds_per_family=args.external_rounds_per_family)
        print(json.dumps(report.to_dict(), indent=2, sort_keys=True))
        return 0
    report = controller.run_go_no_go(
        provider_credentials_supplied=args.provider,
        live_provider_calls_verified=args.live_calls,
        production_deployment_validated=args.deployment,
        third_party_security_signoff=args.security,
        legal_privacy_signoff=args.legal,
        customer_pilot_telemetry=args.customer_pilot,
        stress_runs=args.stress_runs,
        external_rounds_per_family=args.external_rounds_per_family,
    )
    print(json.dumps(report.to_dict(), indent=2, sort_keys=True))
    return 0 if report.deployment_readiness in {"GO", "NO-GO"} else 1


if __name__ == "__main__":
    raise SystemExit(main())
