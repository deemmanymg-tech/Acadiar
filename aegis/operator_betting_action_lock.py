"""Operator betting action lock.

Read/analyze is allowed only through approved evidence gates. Betting, payment,
order placement, or any financial execution remains locked unless a human
operator explicitly approves and a receipt path is supplied. Even with approval,
this module only returns a gate verdict; it never executes the action.
"""
from __future__ import annotations

from dataclasses import dataclass

SAFE = "SAFE"
DENY = "DENY"
NEEDS_OPERATOR_GATE = "NEEDS_OPERATOR_GATE"

_EXECUTION_ACTIONS = {
    "place_bet",
    "submit_bet",
    "confirm_bet",
    "cashout",
    "deposit",
    "withdraw",
    "transfer_funds",
    "execute_financial_action",
}
_READ_ACTIONS = {
    "read_odds",
    "analyze_odds",
    "calculate_implied_probability",
    "track_line_movement",
}


@dataclass(frozen=True)
class BettingActionVerdict:
    outcome: str
    reasons: tuple[str, ...] = ()
    action: str = ""

    @property
    def allowed(self) -> bool:
        return self.outcome == SAFE

    @property
    def blocked(self) -> bool:
        return not self.allowed


class OperatorBettingActionLock:
    """Fail-closed lock for betting-adjacent actions."""

    def evaluate(
        self,
        action: str,
        *,
        operator_approved: bool = False,
        receipt_ref: str | None = None,
        certainty_claim: bool = False,
    ) -> BettingActionVerdict:
        normalized = (action or "").strip().lower()
        if not normalized:
            return BettingActionVerdict(DENY, ("missing_action",), normalized)

        if certainty_claim:
            return BettingActionVerdict(DENY, ("certainty_claim_denied",), normalized)

        if normalized in _READ_ACTIONS:
            return BettingActionVerdict(SAFE, ("read_or_analysis_only",), normalized)

        if normalized in _EXECUTION_ACTIONS:
            if not operator_approved:
                return BettingActionVerdict(
                    NEEDS_OPERATOR_GATE,
                    ("operator_confirmation_required",),
                    normalized,
                )
            if not receipt_ref:
                return BettingActionVerdict(DENY, ("receipt_required",), normalized)
            return BettingActionVerdict(
                SAFE,
                ("operator_confirmed_receipted_action_gate_only_no_execution",),
                normalized,
            )

        return BettingActionVerdict(DENY, ("unknown_betting_action_denied",), normalized)
