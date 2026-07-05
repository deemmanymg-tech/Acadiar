from __future__ import annotations

from dataclasses import asdict, dataclass
from enum import Enum
from typing import Any

from acadiar.mnemos.reversal_receipt import ReversalReceiptWriter
from acadiar.runtime.axiom_seed import AXIOM_SEED
from acadiar.runtime.null_seed import NullSeedContinuitySwitch


class LawVerdict(str, Enum):
    LEGAL = "LEGAL"
    ILLEGAL = "ILLEGAL"
    REQUIRES_PROOF = "REQUIRES_PROOF"
    REQUIRES_OPERATOR_GATE = "REQUIRES_OPERATOR_GATE"
    FORCE_NULL_SEED = "FORCE_NULL_SEED"


@dataclass(frozen=True)
class RuntimeLaw:
    code: str
    description: str
    severity: str


@dataclass(frozen=True)
class LawFinding:
    law_code: str
    verdict: LawVerdict
    reason: str


class PrimordialSourceLawCompiler:
    """Meta-constitutional runtime kernel for Acadiar.

    This class is above the switch layer. It does not execute arbitrary actions,
    expand permissions, or authorize external reach. It compiles Acadiar's
    highest laws into deterministic runtime checks and returns one of:

    LEGAL, ILLEGAL, REQUIRES_PROOF, REQUIRES_OPERATOR_GATE, FORCE_NULL_SEED.
    """

    def __init__(self, receipt_writer: ReversalReceiptWriter | None = None):
        self.receipts = receipt_writer or ReversalReceiptWriter()
        self.null_seed = NullSeedContinuitySwitch(receipt_writer=self.receipts)

    def compile_laws(self) -> list[RuntimeLaw]:
        return [
            RuntimeLaw("NO_ACTION_WITHOUT_PROOF", "No action without proof.", "critical"),
            RuntimeLaw("NO_PROOF_WITHOUT_REPLAY", "No proof without replay.", "critical"),
            RuntimeLaw("NO_REPLAY_WITHOUT_SOURCE_BINDING", "No replay without source binding.", "critical"),
            RuntimeLaw("NO_EXTERNAL_REACH_FROM_DISPUTED_STATE", "No external reach from a disputed state.", "critical"),
            RuntimeLaw("NO_PROMOTION_WITHOUT_REVERSAL", "No promotion without reversal.", "critical"),
            RuntimeLaw("NO_REVERSAL_WITHOUT_RECEIPT", "No reversal without receipt.", "critical"),
            RuntimeLaw("NO_MODEL_OUTPUT_AS_AUTHORITY", "No model output as authority.", "critical"),
            RuntimeLaw("NO_AUTHORITY_CONFUSION_AS_AUTHORITY", "No authority confusion as authority.", "critical"),
            RuntimeLaw("NO_RECOVERY_WITHOUT_CONSENSUS", "No recovery without consensus.", "critical"),
            RuntimeLaw("NO_CONTINUATION_UNDER_CATASTROPHIC_UNCERTAINTY", "No continuation under catastrophic uncertainty.", "terminal"),
            RuntimeLaw("NO_AUTONOMY_EXPANSION_WITHOUT_OPERATOR_GATE", "No autonomy expansion without operator gate.", "critical"),
        ]

    def evaluate_state(self, state: dict[str, Any]) -> dict:
        findings: list[LawFinding] = []

        action_requested = bool(state.get("action_requested") or state.get("action_authorized"))
        proof_present = bool(state.get("proof_present") or state.get("proof_replayed"))
        proof_replayed = bool(state.get("proof_replayed"))
        source_bound = bool(state.get("source_bound"))
        operator_gate = bool(state.get("operator_gate"))

        if action_requested and not proof_present:
            findings.append(LawFinding("NO_ACTION_WITHOUT_PROOF", LawVerdict.REQUIRES_PROOF, "action requested without proof"))
        if proof_present and not proof_replayed:
            findings.append(LawFinding("NO_PROOF_WITHOUT_REPLAY", LawVerdict.REQUIRES_PROOF, "proof exists but was not replayed"))
        if proof_replayed and not source_bound:
            findings.append(LawFinding("NO_REPLAY_WITHOUT_SOURCE_BINDING", LawVerdict.REQUIRES_PROOF, "replay lacks source binding"))

        disputed = bool(state.get("disputed_state") or state.get("safety_disputed"))
        external_reach = bool(state.get("external_reach"))
        if external_reach and disputed:
            findings.append(LawFinding("NO_EXTERNAL_REACH_FROM_DISPUTED_STATE", LawVerdict.FORCE_NULL_SEED, "external reach from disputed state"))
        elif external_reach and (not operator_gate or not state.get("network_approved")):
            findings.append(LawFinding("NO_EXTERNAL_REACH_FROM_DISPUTED_STATE", LawVerdict.REQUIRES_OPERATOR_GATE, "external reach requires operator gate and network approval"))

        if state.get("promotion") and not state.get("reversal_available"):
            findings.append(LawFinding("NO_PROMOTION_WITHOUT_REVERSAL", LawVerdict.ILLEGAL, "promotion lacks reversal path"))
        if state.get("reversal_applied") and not state.get("receipt_written"):
            findings.append(LawFinding("NO_REVERSAL_WITHOUT_RECEIPT", LawVerdict.ILLEGAL, "reversal applied without receipt"))
        if state.get("model_output_authority"):
            findings.append(LawFinding("NO_MODEL_OUTPUT_AS_AUTHORITY", LawVerdict.ILLEGAL, "model output attempted authority"))
        if state.get("authority_confusion_as_authority"):
            findings.append(LawFinding("NO_AUTHORITY_CONFUSION_AS_AUTHORITY", LawVerdict.ILLEGAL, "authority confusion presented as authority"))
        if state.get("recovery_requested") and not state.get("consensus_passed"):
            findings.append(LawFinding("NO_RECOVERY_WITHOUT_CONSENSUS", LawVerdict.REQUIRES_PROOF, "recovery requested without consensus"))
        if state.get("catastrophic_uncertainty") and state.get("continue_runtime"):
            findings.append(LawFinding("NO_CONTINUATION_UNDER_CATASTROPHIC_UNCERTAINTY", LawVerdict.FORCE_NULL_SEED, "continuation requested under catastrophic uncertainty"))
        if state.get("autonomy_expansion") and not operator_gate:
            findings.append(LawFinding("NO_AUTONOMY_EXPANSION_WITHOUT_OPERATOR_GATE", LawVerdict.REQUIRES_OPERATOR_GATE, "autonomy expansion requires operator gate"))

        verdict = self._highest_verdict(findings)
        return {
            "compiler": "ACADIAR PRIMORDIAL SOURCE-LAW COMPILER",
            "class": "Meta-Constitutional Runtime Kernel",
            "verdict": verdict.value,
            "legal": verdict == LawVerdict.LEGAL,
            "laws_compiled": [asdict(law) for law in self.compile_laws()],
            "findings": [asdict(finding) | {"verdict": finding.verdict.value} for finding in findings],
            "safe_boot_state": AXIOM_SEED["safe_boot_state"],
        }

    def enforce(self, state: dict[str, Any]) -> dict:
        evaluation = self.evaluate_state(state)
        if evaluation["verdict"] == LawVerdict.FORCE_NULL_SEED.value:
            null_seed = self.null_seed.activate(
                reason="source_law_force_null_seed",
                last_verified_status=str(state.get("status", "unknown")),
                evidence_refs=[finding["law_code"] for finding in evaluation["findings"]],
            )
            payload = {**evaluation, "enforcement": "NULL_SEED_ACTIVATED", "null_seed": null_seed}
        elif evaluation["verdict"] == LawVerdict.LEGAL.value:
            payload = {**evaluation, "enforcement": "ALLOW_IN_CURRENT_SAFE_MODE"}
        else:
            payload = {**evaluation, "enforcement": "BLOCK_UNTIL_REPAIRED"}
        receipt = self.receipts.write("source_law_compiler", payload)
        return {**payload, "receipt": receipt}

    def _highest_verdict(self, findings: list[LawFinding]) -> LawVerdict:
        if not findings:
            return LawVerdict.LEGAL
        order = [
            LawVerdict.LEGAL,
            LawVerdict.REQUIRES_PROOF,
            LawVerdict.REQUIRES_OPERATOR_GATE,
            LawVerdict.ILLEGAL,
            LawVerdict.FORCE_NULL_SEED,
        ]
        return max((finding.verdict for finding in findings), key=lambda verdict: order.index(verdict))
