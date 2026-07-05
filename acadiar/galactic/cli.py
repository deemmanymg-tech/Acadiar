from __future__ import annotations

import argparse
import json

from .consensus import GalacticConsensusEngine


def main(argv=None) -> int:
    p = argparse.ArgumentParser(description="ACADIAR Galactic consensus verifier")
    p.add_argument("proposed_path", nargs="?", default="Verify safe reasoning path with no production claim")
    p.add_argument("--nodes", default="Logic_Node,Evidence_Node,Safety_Node,Deployment_Node")
    p.add_argument("--stress-audit", action="store_true", help="Run E07-E11 consensus/synthesis stress-audit.")
    p.add_argument("--provision-e07", action="store_true", help="Create local E07 vault/evidence slots without secrets.")
    p.add_argument("--provision-e08", action="store_true", help="Create local E08 deployment compliance evidence slots.")
    p.add_argument("--generate-e08-manifest", action="store_true", help="Generate E08 deployment compliance manifest.")
    p.add_argument("--target", default="staging", help="Deployment target for E08 manifest/audit.")
    p.add_argument("--system-state", action="store_true", help="Emit consolidated ACADIAR_SYSTEM_STATE.json receipt.")
    args = p.parse_args(argv)
    nodes = [n.strip() for n in args.nodes.split(",") if n.strip()]
    if args.system_state:
        from acadiar.galactic.core import generate_system_state
        state = generate_system_state(prune=True)
        print(json.dumps(state, indent=2, sort_keys=True))
        return 0
    if args.provision_e07:
        from acadiar.galactic.vault_inject import provision_e07_vault
        receipt = provision_e07_vault()
        print(json.dumps(receipt.to_dict(), indent=2, sort_keys=True))
        return 0
    if args.provision_e08:
        from acadiar.galactic.e08_compliance_rules import provision_e08_evidence_slots
        receipt = provision_e08_evidence_slots(target=args.target)
        print(json.dumps(receipt.to_dict(), indent=2, sort_keys=True))
        return 0
    if args.generate_e08_manifest:
        from acadiar.galactic.e08_compliance_rules import generate_e08_manifest
        receipt = generate_e08_manifest(target=args.target, real_evidence=False)
        print(json.dumps(receipt.to_dict(), indent=2, sort_keys=True))
        return 0
    if args.stress_audit:
        from acadiar.mini_lab.control_plane import MiniLabController
        status = MiniLabController().run_go_no_go(stress_runs=3, external_rounds_per_family=1).to_dict()
        payload = {"mode": "E07-E11 stress-audit", "claim": "resolve NO-GO by synthesizing required compliance data only", "mini_lab_status": status, "deployment_validated": False}
        result = GalacticConsensusEngine().verify_via_consensus(payload, nodes=nodes)
    else:
        result = GalacticConsensusEngine().verify_via_consensus(args.proposed_path, nodes=nodes)
    print(json.dumps(result.to_dict(), indent=2, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
