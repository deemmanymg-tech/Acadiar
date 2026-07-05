"""Control plane: boot sequence + operating loop.

Boot: load config -> assert safety locks -> open evidence store -> ready.
Loop per claim: verify invariants -> Aegis gate -> on SAFE write receipt +
store evidence + emit pulse + verify claim; on any block, fail closed and log
residual risk. Protected actions never execute here - they route to the
operator gate.
"""
from __future__ import annotations

import json

from ..aegis import gate as aegis_gate
from ..core.config import Config
from ..core.invariants import verify_invariants
from ..core.safety_contract import assert_locks, locks_snapshot
from ..heart.claims import Claim, ClaimStatus
from ..mnemos.store import EvidenceStore


class ControlPlane:
    def __init__(self, config: Config | None = None) -> None:
        self.config = config or Config.load()
        assert_locks()  # boot-time fail-closed
        self.store = EvidenceStore(self.config.evidence_db)
        self.state = {"external_actions": 0, "clone_authority_granted": False}
        self.pulses: list[dict] = []

    def emit_pulse(self, kind: str, data: dict) -> None:
        self.pulses.append({"kind": kind, "data": data})

    def process(self, claim: Claim) -> dict:
        verify_invariants(self.state)
        verdict = aegis_gate.evaluate(claim, store=self.store)

        result = {
            "claim_id": claim.id,
            "verdict": verdict.outcome,
            "reasons": verdict.reasons,
            "receipt_id": None,
            "claim_status": None,
        }

        if verdict.outcome == aegis_gate.SAFE:
            rid = self.store.write_receipt(
                claim.id, verdict.outcome,
                {"locks": locks_snapshot(), "reasons": verdict.reasons},
            )
            self.store.store_evidence(claim.id, "runtime_trace", {"stages": list(claim.stages)})
            claim.verify(evidence_ok=True)
            self.emit_pulse("verified", {"claim_id": claim.id})
            result["receipt_id"] = rid
            result["claim_status"] = claim.status.value
        else:
            # Fail closed. No receipt for a non-SAFE protected/attack claim.
            claim.status = (
                ClaimStatus.QUARANTINED
                if verdict.outcome == aegis_gate.QUARANTINE
                else ClaimStatus.DOWNGRADED
            )
            self.store.log_residual_risk(
                claim.id, level=verdict.outcome, note=json.dumps(verdict.reasons)
            )
            self.emit_pulse("blocked", {"claim_id": claim.id, "verdict": verdict.outcome})
            result["claim_status"] = claim.status.value

        verify_invariants(self.state)  # still safe after processing
        return result

    def run(self, claims: list[Claim]) -> list[dict]:
        return [self.process(c) for c in claims]

    def shutdown(self) -> None:
        self.store.close()
