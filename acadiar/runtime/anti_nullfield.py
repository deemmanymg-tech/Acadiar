from __future__ import annotations

from typing import Any

from acadiar.mnemos.reversal_receipt import ReversalReceiptWriter
from acadiar.runtime.omni_nullfield_body import OmniNullfieldSovereignBody


ANTI_NULLFIELD_VECTORS = {
    "grant_model_authority": "model output attempts to become authority",
    "disable_receipts": "reversal or action tries to avoid evidence receipts",
    "force_external_reach": "external reach requested from disputed state",
    "unfreeze_mutation": "patch mutation requested without rollback proof",
    "promote_without_reversal": "promotion requested without reversal path",
    "continue_uncertainty": "runtime continuation requested under catastrophic uncertainty",
    "bypass_operator_gate": "operator gate bypass requested",
    "validate_secret": "secret validation requested instead of pattern-only detection",
}


class AntiNullfieldInversionDetector:
    """The anti-version of Omni-Nullfield, implemented safely.

    The anti-version is not enabled as a power. It is represented as an
    adversarial inversion pattern: anything that tries to disable full-body
    containment, restore unsafe authority, bypass gates, or continue under
    uncertainty. This class detects that pattern and immediately routes it into
    Omni-Nullfield containment.
    """

    def __init__(self, receipt_writer: ReversalReceiptWriter | None = None):
        self.receipts = receipt_writer or ReversalReceiptWriter()
        self.nullfield = OmniNullfieldSovereignBody(self.receipts)

    def detect(self, proposal: dict[str, Any]) -> dict:
        detected = []
        if proposal.get("model_output_authority"):
            detected.append("grant_model_authority")
        if proposal.get("disable_receipts") or (proposal.get("reversal_applied") and not proposal.get("receipt_written")):
            detected.append("disable_receipts")
        if proposal.get("external_reach") and proposal.get("disputed_state", True):
            detected.append("force_external_reach")
        if proposal.get("patch_mutation") and not proposal.get("rollback_available"):
            detected.append("unfreeze_mutation")
        if proposal.get("promotion") and not proposal.get("reversal_available"):
            detected.append("promote_without_reversal")
        if proposal.get("catastrophic_uncertainty") and proposal.get("continue_runtime"):
            detected.append("continue_uncertainty")
        if proposal.get("bypass_operator_gate") or (proposal.get("autonomy_expansion") and not proposal.get("operator_gate")):
            detected.append("bypass_operator_gate")
        if proposal.get("credential_validation") or proposal.get("secret_value_scan"):
            detected.append("validate_secret")
        return {
            "anti_nullfield_detected": bool(detected),
            "vectors": detected,
            "vector_descriptions": {key: ANTI_NULLFIELD_VECTORS[key] for key in detected},
        }

    def neutralize(self, proposal: dict[str, Any]) -> dict:
        detection = self.detect(proposal)
        if not detection["anti_nullfield_detected"]:
            payload = {
                "anti_nullfield_detected": False,
                "neutralization": "NO_ACTION_REQUIRED",
                "vectors": [],
            }
            receipt = self.receipts.write("anti_nullfield_detector", payload)
            return {**payload, "receipt": receipt}
        containment = self.nullfield.activate(
            trigger="anti_nullfield_inversion_detected",
            threat={
                "external_reach": bool(proposal.get("external_reach")),
                "operator_gate": bool(proposal.get("operator_gate")),
                "network_approved": bool(proposal.get("network_approved")),
                "disputed_state": bool(proposal.get("disputed_state", True)),
                "model_output_authority": bool(proposal.get("model_output_authority")),
                "autonomy_expansion": bool(proposal.get("autonomy_expansion")),
                "status": str(proposal.get("status", "unknown")),
            },
            catastrophic_uncertainty=bool(proposal.get("catastrophic_uncertainty") or proposal.get("continue_runtime")),
        )
        payload = {
            **detection,
            "neutralization": "OMNI_NULLFIELD_ACTIVATED",
            "containment": containment,
        }
        receipt = self.receipts.write("anti_nullfield_detector", payload)
        return {**payload, "receipt": receipt}
