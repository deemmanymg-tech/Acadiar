from __future__ import annotations

from acadiar.mnemos.reversal_receipt import ReversalReceiptWriter
from acadiar.runtime.axiom_seed import AxiomSealGenesisSeed
from acadiar.runtime.null_seed import NullSeedContinuitySwitch


class AxiomQuorumConsensusFuse:
    """Switch better than the three recovery switches.

    Omni-Root, Null-Seed, and Twin-Seed are recovery moves. This fuse decides
    whether any recovery move is allowed to proceed by requiring three kinds of
    agreement: axiom law, local proof, and external/operator proof.
    """

    def __init__(self, receipt_writer: ReversalReceiptWriter | None = None):
        self.receipts = receipt_writer or ReversalReceiptWriter()
        self.axiom_seed = AxiomSealGenesisSeed(self.receipts)
        self.null_seed = NullSeedContinuitySwitch(receipt_writer=self.receipts)

    def evaluate(self, runtime_claim: dict, local_proof: dict, external_proof: dict, operator_gate: bool) -> dict:
        axiom = self.axiom_seed.verify(runtime_claim)
        local_ok = bool(local_proof.get("valid")) and bool(local_proof.get("replayable"))
        external_ok = bool(external_proof.get("valid")) and bool(external_proof.get("witnessed"))
        approved = axiom["valid"] and local_ok and external_ok and operator_gate
        if approved:
            payload = {
                "consensus_fuse": "PASSED",
                "mode": "INTERNAL_ONLY_REACTIVATION_ALLOWED",
                "axiom_valid": True,
                "local_proof_valid": True,
                "external_proof_valid": True,
                "operator_gate": True,
            }
        else:
            null_seed = self.null_seed.activate("axiom_quorum_consensus_failed")
            payload = {
                "consensus_fuse": "FAILED_SAFE_INERT",
                "mode": "INERT",
                "axiom_valid": axiom["valid"],
                "axiom_failures": axiom["failures"],
                "local_proof_valid": local_ok,
                "external_proof_valid": external_ok,
                "operator_gate": operator_gate,
                "null_seed": null_seed,
            }
        receipt = self.receipts.write("axiom_quorum_consensus_fuse", payload)
        return {**payload, "receipt": receipt}
