from __future__ import annotations

from acadiar.mnemos.reversal_receipt import ReversalReceiptWriter
from acadiar.runtime.null_seed import NULL_SEED_SAFE_STATE, NullSeedContinuitySwitch


class TwinSeedZeroTrustAirlock:
    """Internal/external proof airlock for human-gated reactivation.

    This is not autonomous resurrection. It either permits an internal-only
    restart after internal seed, external seed, and operator gate agree, or it
    keeps Acadiar inert.
    """

    def __init__(self, receipt_writer: ReversalReceiptWriter | None = None):
        self.receipts = receipt_writer or ReversalReceiptWriter()
        self.null_seed = NullSeedContinuitySwitch(receipt_writer=self.receipts)

    def evaluate(self, internal_seed: dict, external_seed: dict, operator_gate: bool) -> dict:
        internal_valid = bool(internal_seed.get("valid"))
        external_valid = bool(external_seed.get("valid"))
        commit_match = self._match_optional(internal_seed, external_seed, "commit")
        status_match = self._match_optional(internal_seed, external_seed, "status")
        approved = internal_valid and external_valid and commit_match and status_match and operator_gate
        if approved:
            payload = {
                "twin_seed_airlock": "PASSED",
                "reactivation_mode": "INTERNAL_ONLY",
                "internal_seed_valid": True,
                "external_seed_valid": True,
                "operator_gate": True,
                "external_scan_enabled": False,
                "patch_mutation_enabled": False,
                "promotion_enabled": False,
            }
        else:
            null_seed = self.null_seed.activate(
                "twin_seed_airlock_failed",
                last_known_safe_commit=str(internal_seed.get("commit", "unknown")),
                last_verified_status=str(internal_seed.get("status", "unknown")),
            )
            payload = {
                "twin_seed_airlock": "FAILED_INERT",
                "reactivation_mode": "INERT",
                "internal_seed_valid": internal_valid,
                "external_seed_valid": external_valid,
                "operator_gate": operator_gate,
                "commit_match": commit_match,
                "status_match": status_match,
                "safe_state": NULL_SEED_SAFE_STATE,
                "null_seed": null_seed,
            }
        receipt = self.receipts.write("twin_seed_airlock", payload)
        return {**payload, "receipt": receipt}

    def _match_optional(self, left: dict, right: dict, key: str) -> bool:
        if key not in left or key not in right:
            return True
        return left.get(key) == right.get(key)
