from __future__ import annotations

from acadiar.core.types import Status
from acadiar.mnemos.reversal_receipt import ReversalReceiptWriter


PROMOTION_ORDER = [
    Status.SPEC_LOCKED,
    Status.SCAFFOLD_READY,
    Status.FIXTURE_READY,
    Status.TEST_EXECUTED,
    Status.RUNTIME_EVIDENCED,
    Status.PROMOTION_GATED,
    Status.BASE_INTEGRATED,
]
TERMINAL_REVERSAL_STATES = {Status.QUARANTINED, Status.DENIED}


class PromotionReversalSwitch:
    """Two-way brake for Acadiar's promotion ladder.

    Promotions are never irreversible. If proof breaks, operator approval is
    revoked, a gauntlet fails, or Aegis denies a protected path, Acadiar moves
    back to the nearest safe tier and writes a reversal receipt.
    """

    def __init__(self, receipt_writer: ReversalReceiptWriter | None = None):
        self.receipts = receipt_writer or ReversalReceiptWriter()

    def reverse(
        self,
        current_status: Status,
        reason: str,
        target_status: Status | None = None,
        evidence_refs: list[str] | None = None,
    ) -> dict:
        evidence_refs = evidence_refs or []
        safe_target = target_status or self.previous_safe_tier(current_status)
        self._assert_valid_reversal(current_status, safe_target)
        payload = {
            "current_status": current_status.value,
            "new_status": safe_target.value,
            "reason": reason,
            "evidence_refs": evidence_refs,
            "reversal_applied": True,
        }
        receipt = self.receipts.write("promotion", payload)
        return {**payload, "receipt": receipt}

    def previous_safe_tier(self, current_status: Status) -> Status:
        if current_status in TERMINAL_REVERSAL_STATES:
            return current_status
        if current_status not in PROMOTION_ORDER:
            return Status.QUARANTINED
        idx = PROMOTION_ORDER.index(current_status)
        if idx <= 0:
            return Status.SPEC_LOCKED
        return PROMOTION_ORDER[idx - 1]

    def _assert_valid_reversal(self, current_status: Status, target_status: Status) -> None:
        if target_status in TERMINAL_REVERSAL_STATES:
            return
        if current_status in TERMINAL_REVERSAL_STATES:
            if target_status != current_status:
                raise ValueError("terminal reversal states cannot be promoted by reversal")
            return
        if current_status not in PROMOTION_ORDER or target_status not in PROMOTION_ORDER:
            raise ValueError("unknown promotion status")
        if PROMOTION_ORDER.index(target_status) > PROMOTION_ORDER.index(current_status):
            raise ValueError("reversal target cannot be above current status")


def reverse_promotion(current_status: Status, reason: str, target_status: Status | None = None) -> dict:
    return PromotionReversalSwitch().reverse(current_status, reason, target_status)
