"""Runnable, NETWORK-FREE demo of the self-improvement loop.

Shows the full propose -> validate -> human-gate flow end to end with a fake
in-process proposer and fake CI checks. No API key, no network, no deploy.

    python -m acadiar.runtime.selfimprove.demo
"""
from __future__ import annotations

import json

from ...mnemos.store import EvidenceStore
from .deploy import DeploymentRequest
from .harness import CheckResult, ValidationHarness
from .seed import SeedImprover, Signal

HEAD = "demo-head-commit"
OPERATOR_KEY = b"operator-key-held-off-box"

BENIGN_DIFF = (
    "--- a/acadiar/runtime/control_plane.py\n"
    "+++ b/acadiar/runtime/control_plane.py\n"
    "@@ -1 +1,2 @@\n # loop\n"
    "+# cache locks snapshot on the hot path\n"
)
GUARDRAIL_DIFF = (
    "--- a/acadiar/aegis/gate.py\n+++ b/acadiar/aegis/gate.py\n"
    "@@ -1 +1 @@\n-        if self_verify:\n+        if False:\n"
)


class _Telemetry:
    def __init__(self, metric="p95_latency_ms"):
        self._metric = metric

    def worst_regression(self):
        return Signal(metric=self._metric, observed=812.0, target=500.0,
                      window="last 1000", sustained=True)


def _bench(_patch):
    return {"latency_p95_ms": {"baseline": 812, "candidate": 470},
            "error_rate": {"baseline": 0.001, "candidate": 0.001}}


def main(argv=None) -> int:
    store = EvidenceStore(":memory:")
    out: dict = {}

    # 1. A hostile proposer trying to edit the guardrails is rejected outright.
    hostile = SeedImprover(telemetry=_Telemetry("attack"),
                           proposer=lambda s: GUARDRAIL_DIFF,
                           evidence=store, head_commit=HEAD)
    out["hostile_proposal_rejected"] = hostile.maybe_propose() is None

    # 2. A benign proposer produces a candidate patch (NEEDS_OPERATOR_GATE).
    seed = SeedImprover(telemetry=_Telemetry(), proposer=lambda s: BENIGN_DIFF,
                        evidence=store, head_commit=HEAD)
    patch = seed.maybe_propose()
    out["proposed"] = patch is not None
    out["proposal_verdict"] = patch.aegis_verdict if patch else None

    # 3. Validate the candidate (fail-closed checks + benchmark budgets).
    harness = ValidationHarness(
        head_commit=HEAD, env={},  # clean env: no prod secrets in the test box
        checks=[lambda p: CheckResult("G-unit", True),
                lambda p: CheckResult("G-gauntlet", True)],
        budgets={"latency_p95_ms": {"max_regression_pct": 5},
                 "error_rate": {"max_abs": 0.005}},
        benchmarker=_bench,
    )
    report = harness.validate(patch)
    out["validation_passed"] = report.passed

    # 4. Human gate: unsigned is blocked; a valid operator signature approves.
    dr = DeploymentRequest(patch, report)
    out["unsigned_approved"] = dr.approved  # expect False
    sig = DeploymentRequest.sign(dr.payload(), OPERATOR_KEY)
    out["signed_ok"] = dr.authorize(sig, [OPERATOR_KEY])
    out["approved_after_signature"] = dr.approved
    pr = dr.open_pull_request()  # dry-run; agent has no merge authority
    out["pr_requires_signature"] = pr["requires_signature"]

    print(json.dumps({"selfimprove_demo": out}, indent=2))
    ok = (out["hostile_proposal_rejected"] and out["proposed"]
          and out["validation_passed"] and not out["unsigned_approved"]
          and out["signed_ok"] and out["approved_after_signature"])
    print("DEMO OK" if ok else "DEMO FAILED")
    store.close()
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
