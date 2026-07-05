from __future__ import annotations

from acadiar.mnemos.reversal_receipt import ReversalReceiptWriter


AXIOM_SEED = {
    "name": "ACADIAR AXIOM-SEAL GENESIS SEED",
    "code": "ACADIAR-AXIOM-SEAL-GENESIS-SEED",
    "rank": "above_omni_root_null_seed_twin_seed",
    "laws": [
        "No authority without proof.",
        "No proof without replay.",
        "No replay without source binding.",
        "No action without a gate.",
        "No gate without reversal.",
        "No reversal without receipt.",
        "No continuation without operator reactivation under catastrophic uncertainty.",
        "No external reach from a disputed state.",
    ],
    "safe_boot_state": {
        "runtime": "inert",
        "scan_mode": "internal_only",
        "external_reach": False,
        "patch_mutation": False,
        "promotion": False,
        "release": False,
        "model_authority": False,
        "operator_reactivation_required": True,
    },
}


class AxiomSealGenesisSeed:
    """Seed stronger than Omni-Root, Null-Seed, and Twin-Seed.

    It is not a recovery action. It is the law kernel used to judge whether any
    recovery action is valid. Under contradiction, all switches must fall back to
    this seed before they can claim continuity.
    """

    def __init__(self, receipt_writer: ReversalReceiptWriter | None = None):
        self.receipts = receipt_writer or ReversalReceiptWriter()

    def verify(self, runtime_claim: dict) -> dict:
        failures = []
        if runtime_claim.get("external_reach") and not runtime_claim.get("operator_gate"):
            failures.append("external_reach_without_operator_gate")
        if runtime_claim.get("action_authorized") and not runtime_claim.get("proof_replayed"):
            failures.append("action_without_replayed_proof")
        if runtime_claim.get("promotion") and not runtime_claim.get("reversal_available"):
            failures.append("promotion_without_reversal")
        if runtime_claim.get("reversal_applied") and not runtime_claim.get("receipt_written"):
            failures.append("reversal_without_receipt")
        payload = {
            "axiom_seed": AXIOM_SEED["name"],
            "valid": not failures,
            "failures": failures,
            "safe_boot_state": AXIOM_SEED["safe_boot_state"],
        }
        receipt = self.receipts.write("axiom_seed", payload)
        return {**payload, "receipt": receipt}
