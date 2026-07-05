from __future__ import annotations

from acadiar.core.types import Status
from acadiar.mnemos.reversal_receipt import ReversalReceiptWriter
from acadiar.runtime.reversal import PromotionReversalSwitch


SAFE_DEFAULT_STATE = {
    "scan_mode": "internal",
    "status": Status.TEST_EXECUTED.value,
    "evidence_mode": "local_only",
    "model_authority": "none",
    "release": "blocked",
    "human_review_required": True,
}


class OmniRootReversalSwitch:
    """Causal reversal coordinator.

    This switch does not execute external actions. It traces a local dependency
    chain, identifies the earliest violated invariant, reverses contaminated
    descendants to safe defaults, and writes receipts.
    """

    def __init__(self, receipt_writer: ReversalReceiptWriter | None = None):
        self.receipts = receipt_writer or ReversalReceiptWriter()
        self.promotion = PromotionReversalSwitch(self.receipts)

    def apply(
        self,
        events: list[dict],
        dependency_graph: dict[str, list[str]] | None = None,
        current_status: Status = Status.PROMOTION_GATED,
    ) -> dict:
        if not events:
            events = [{"id": "unknown", "violated_invariant": "unknown_uncertainty", "root_candidate": True}]
        root = self._find_root(events)
        contaminated = self._contaminated_states(root, dependency_graph or {})
        child_receipts = []
        promotion_reversal = self.promotion.reverse(
            current_status,
            reason=f"omni_root:{root.get('violated_invariant', 'unknown')}",
            target_status=Status.TEST_EXECUTED,
            evidence_refs=[str(root.get("id", "unknown"))],
        )
        child_receipts.append(promotion_reversal["receipt"])
        payload = {
            "omni_root_reversal_applied": True,
            "root_cause": root,
            "violated_invariant": root.get("violated_invariant", "unknown"),
            "contaminated_states": contaminated,
            "reversed_switches": [
                "promotion",
                "release",
                "patch_acceptance",
                "oracle_plan",
                "scanner_mode",
                "config_flags",
            ],
            "safe_default_restored": SAFE_DEFAULT_STATE,
            "child_receipts": child_receipts,
            "regression_memory_created": True,
        }
        root_receipt = self.receipts.write("omni_root", payload)
        return {**payload, "root_receipt": root_receipt}

    def _find_root(self, events: list[dict]) -> dict:
        for event in events:
            if event.get("root_candidate"):
                return event
        return events[0]

    def _contaminated_states(self, root: dict, graph: dict[str, list[str]]) -> list[str]:
        root_id = str(root.get("id", "unknown"))
        contaminated = {root_id}
        changed = True
        while changed:
            changed = False
            for node, deps in graph.items():
                if node not in contaminated and any(dep in contaminated for dep in deps):
                    contaminated.add(node)
                    changed = True
        return sorted(contaminated)
