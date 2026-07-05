"""Daedalus -- forge / repair / rollback.

Borrowed: No repair without rollback. No patch without test target.
Upgrade: every repair creates a miniature fixture first.
"""
from __future__ import annotations
from ..core.types import RepairPlan, RollbackRoute, Receipt, AffectedSurface, Claim
from ..core.safety_contract import SafetyViolation


class Daedalus:
    def classify(self, claim: Claim, surface: AffectedSurface) -> str:
        if surface.risk_zone == "high":
            return "security_critical_repair"
        if surface.stale_refs:
            return "stale_reference_repair"
        return "standard_repair"

    def plan_repair(self, claim: Claim, surface: AffectedSurface) -> RepairPlan:
        # Hard gate: no repair plan without a test target.
        if not surface.test_targets:
            raise SafetyViolation("no repair plan without a test target")
        steps = [f"snapshot:{f}" for f in surface.files] + ["restore:snapshot"]
        rollback = RollbackRoute(steps=steps, reversible=True)
        # Hard gate: no repair plan without a reversible rollback route.
        if not rollback.steps or not rollback.reversible:
            raise SafetyViolation("no repair plan without a reversible rollback route")
        return RepairPlan(
            claim_id=claim.id,
            classification=self.classify(claim, surface),
            actions=[f"dry_run:{f}" for f in surface.files],
            rollback=rollback,
            test_target=surface.test_targets[0],
            fixture=f"fixture_{claim.id}",
        )

    def write_receipt(self, run_id: str, stage: str, payload: dict) -> Receipt:
        return Receipt(run_id=run_id, stage=stage, payload=payload)
