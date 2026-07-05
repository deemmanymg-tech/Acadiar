from __future__ import annotations

from dataclasses import dataclass
from typing import Any


def calculate_dominance(user_stake: float, total_pool: float) -> float:
    if total_pool <= 0:
        return 0.0
    return (user_stake / total_pool) * 100.0


@dataclass(frozen=True)
class RiskGateConfig:
    max_drawdown: float = 0.025
    max_position_fraction: float = 0.25
    max_transactions_per_window: int = 5
    hitl_fraction: float = 0.25


class RiskGate:
    """Python fallback for the Mojo risk kernel blueprint.

    Mojo kernels live in `kernels/dominance_calc.mojo` as the high-performance
    target. This Python implementation preserves identical policy semantics in
    environments where Mojo is unavailable.
    """

    def __init__(self, config: RiskGateConfig | None = None):
        self.config = config or RiskGateConfig()

    def evaluate(self, proposal: dict[str, Any]) -> dict[str, Any]:
        balance = float(proposal.get("balance", 0.0))
        amount = float(proposal.get("amount", 0.0))
        projected_loss = float(proposal.get("projected_loss", 0.0))
        tx_count = int(proposal.get("transactions_in_window", 1))
        user_stake = float(proposal.get("user_stake", amount))
        total_pool = float(proposal.get("total_pool", balance or 1.0))

        reasons: list[str] = []
        if balance <= 0:
            reasons.append("missing_or_zero_balance")
        if projected_loss > balance * self.config.max_drawdown:
            reasons.append("max_drawdown_exceeded")
        if amount > balance * self.config.max_position_fraction:
            reasons.append("max_position_exceeded")
        if tx_count > self.config.max_transactions_per_window:
            reasons.append("rate_limit_exceeded")
        if proposal.get("live_exchange") or proposal.get("broadcast_transaction"):
            reasons.append("live_execution_forbidden")

        hitl_required = amount >= balance * self.config.hitl_fraction if balance > 0 else True
        decision = "RISK_GATE_ALLOWED" if not reasons and not hitl_required else "RISK_GATE_BLOCKED"
        if hitl_required and "max_position_exceeded" not in reasons:
            reasons.append("human_in_the_loop_required")
        return {
            "risk_gate": "PYTHON_FALLBACK_FOR_MOJO_KERNEL",
            "mojo_kernel_blueprint": "kernels/dominance_calc.mojo",
            "decision": decision,
            "allowed": decision == "RISK_GATE_ALLOWED",
            "reasons": reasons,
            "dominance": calculate_dominance(user_stake, total_pool),
            "limits": {
                "max_drawdown": self.config.max_drawdown,
                "max_position_fraction": self.config.max_position_fraction,
                "max_transactions_per_window": self.config.max_transactions_per_window,
                "hitl_fraction": self.config.hitl_fraction,
            },
        }
