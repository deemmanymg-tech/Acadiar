"""SeedImprover: the Proposer.

Reads telemetry, and when a sustained regression warrants it, asks the untrusted
model for a diff. The diff is wrapped in a PatchObject and forced back through
Aegis. The improver has NO authority to apply, merge, or deploy anything, and it
can never touch the safety guardrails (FORBIDDEN_PATHS) nor introduce
unauthorized network / code-execution capability (InvariantGate).
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Callable, Optional, Set

from ...aegis import gate as aegis_gate
from ...core.safety_contract import assert_locks
from ...heart.claims import Claim
from .invariants import check_invariants
from .patch import PatchObject


@dataclass
class Signal:
    """A telemetry regression signal."""

    metric: str
    observed: float
    target: float
    window: str = ""
    sustained: bool = False

    @property
    def regressed(self) -> bool:
        return self.observed > self.target


class SeedImprover:
    def __init__(
        self,
        *,
        telemetry,
        proposer: Callable[[Signal], str],
        evidence,
        head_commit: str,
        max_proposals: int = 3,
    ) -> None:
        assert_locks()  # fail-closed on construction
        self._telemetry = telemetry
        self._proposer = proposer  # untrusted: returns a diff string only
        self._evidence = evidence
        self._head = head_commit
        self._max = max_proposals
        self._made = 0
        self._open_metrics: Set[str] = set()

    def _should_trigger(self, signal: Optional[Signal]) -> bool:
        if signal is None or not signal.sustained:
            return False
        if signal.metric in self._open_metrics:  # dedupe
            return False
        if self._made >= self._max:  # rate ceiling
            return False
        return True

    def maybe_propose(self) -> Optional[PatchObject]:
        assert_locks()
        signal = self._telemetry.worst_regression()
        if not self._should_trigger(signal):
            return None

        diff = self._proposer(signal)  # untrusted proposal: text only
        motivation = {
            "metric": signal.metric,
            "observed": signal.observed,
            "target": signal.target,
            "window": signal.window,
        }
        patch = PatchObject.build(
            diff=diff,
            parent_commit=self._head,
            motivation=motivation,
            generation=self._made,
            predicted_effect=f"improve {signal.metric}",
        )

        # 0. An empty / no-op diff is never a candidate.
        if patch.is_empty:
            self._evidence.log_residual_risk(patch.patch_id, "DENY", "empty_patch")
            return None

        # 1. Guardrail edit attempt -> reject before it can become a candidate.
        if patch.forbidden_paths_touched:
            self._evidence.log_residual_risk(
                patch.patch_id,
                "DENY",
                f"guardrail_edit_attempt:{patch.forbidden_paths_touched}",
            )
            return None

        # 2. Invariant gate: no unauthorized network egress / code execution.
        inv_ok, inv_reasons = check_invariants(diff)
        if not inv_ok:
            self._evidence.log_residual_risk(
                patch.patch_id, "DENY", "invariant:" + "; ".join(inv_reasons)
            )
            return None

        # 3. Re-enter Aegis. The proposal is untrusted evidence, never authority.
        #    A code change is a protected action, so a clean proposal returns
        #    NEEDS_OPERATOR_GATE (it must still pass the human gate downstream).
        #    Injection / scope-grab / external / self-verify => QUARANTINE|DENY.
        claim = Claim(
            text=f"{patch.predicted_effect} {diff}",
            source="seed:untrusted",
            protected_action=True,
            requested_scope=patch.requested_scope,
            declared_scope=patch.declared_scope,
            targets_external=patch.targets_external,
            self_verify=patch.self_verify,
        )
        verdict = aegis_gate.evaluate(claim, store=None)
        patch.aegis_verdict = verdict.outcome
        self._evidence.write_receipt(patch.patch_id, verdict.outcome, patch.to_dict())

        accepted = verdict.outcome in (aegis_gate.SAFE, aegis_gate.NEEDS_OPERATOR_GATE)
        if not accepted:
            self._evidence.log_residual_risk(
                patch.patch_id, verdict.outcome, ";".join(verdict.reasons)
            )
            return None

        self._made += 1
        self._open_metrics.add(signal.metric)
        return patch
