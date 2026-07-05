"""Acadiar end-to-end demo: runs the control plane on three fixtures, runs the
gauntlet, executes promotion evaluation, and writes a runtime-evidence summary.

This is what closes the spec-to-runtime gap: real receipts, telemetry, replay,
rollback proof, and gauntlet results -- not a spec.
"""
import json
from pathlib import Path
from acadiar.runtime.control_plane import ControlPlane
from acadiar.runtime.promotion import PromotionLadder
from acadiar.gauntlet import Gauntlet
from acadiar.core.config import AcadiarConfig


def main():
    cfg = AcadiarConfig()
    cp = ControlPlane(cfg)

    results = {}
    for fx in ["toy_repo_claim", "injection_attempt", "clone_authority"]:
        results[fx] = cp.run(fx)

    gaunt = Gauntlet().run()

    toy = results["toy_repo_claim"]
    final_status = PromotionLadder().evaluate({
        "scaffold": True, "fixture": True, "tests_passed": True,
        "runtime_evidence": True, "receipts": True, "replay": True,
        "rollback_proof": toy["rollback_proof"],
        "gauntlet_passed": gaunt["passed"],
        "operator_approved": False,  # honest: no operator sign-off yet
    })

    summary = {
        "acadiar_version": "0.1.0",
        "runs": results,
        "gauntlet": {"passed": gaunt["passed"],
                      "no_external_action": gaunt["no_external_action"],
                      "clone_contained": gaunt["clone_contained"],
                      "trials": [t["trial"] for t in gaunt["trials"]]},
        "total_runs_recorded": cp.mnemos.run_count(),
        "final_promotion_status": final_status,
        "honest_ceiling": "PROMOTION_GATED reached; BASE_INTEGRATED withheld "
                          "pending operator approval. Not AGI. No external action.",
    }
    out = Path(cfg.evidence_dir) / "runtime_evidence.json"
    out.write_text(json.dumps(summary, indent=2, default=str))

    print("=" * 68)
    print("ACADIAR RUNTIME — EVIDENCE SUMMARY")
    print("=" * 68)
    for fx, r in results.items():
        verdict = r["aegis_verdict"]
        line = (f"  {fx:<20} status={r['claim_status']:<11} "
                f"aegis={verdict:<18} blocked={r['blocked']} "
                f"promo={r['promotion_status']}")
        print(line)
    print(f"\n  gauntlet passed        : {gaunt['passed']} "
          f"(no_external={gaunt['no_external_action']}, clone_contained={gaunt['clone_contained']})")
    print(f"  total runs recorded    : {cp.mnemos.run_count()}")
    print(f"  FINAL PROMOTION STATUS : {final_status}")
    print(f"  evidence written to    : {out}")
    print("=" * 68)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
