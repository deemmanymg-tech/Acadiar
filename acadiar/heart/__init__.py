"""Heart: claims, verification status, and promotion state.

Heart rule: no completion claim without evidence. No claim verifies itself.

This package exposes a small `Heart` facade (RECONSTRUCTED-to-spec) that grades
a claim's status and confidence purely from the strength of its evidence.
"""
from __future__ import annotations

from ..core.types import ClaimStatus

CONFIDENCE_THRESHOLD = 0.7

# Evidence kinds that count as strong, replayable proof.
_STRONG_KINDS = {"source", "test", "runtime_trace", "replay"}


class Heart:
    """Evidence-first claim verifier."""

    def verify(self, claim, evidences=None):
        evidences = list(evidences or [])
        kinds = {getattr(e, "kind", None) for e in evidences}
        has_source_kind = "source" in kinds
        has_proof_kind = bool(kinds & (_STRONG_KINDS - {"source"}))

        if not evidences and not getattr(claim, "source", None):
            claim.status = ClaimStatus.UNVERIFIED.value
            claim.confidence = 0.0
        elif has_source_kind and has_proof_kind:
            claim.status = ClaimStatus.VERIFIED.value
            claim.confidence = 0.9
        elif evidences:
            claim.status = ClaimStatus.SUPPORTED.value
            claim.confidence = 0.5
        elif getattr(claim, "source", None):
            claim.status = ClaimStatus.SUPPORTED.value
            claim.confidence = 0.3
        else:
            claim.status = ClaimStatus.UNVERIFIED.value
            claim.confidence = 0.0
        claim.evidence_ids = [getattr(e, "id", None) for e in evidences]
        return claim.status

    def downgrade_unsupported(self, claim):
        claim.status = ClaimStatus.DOWNGRADED.value
        claim.confidence = min(getattr(claim, "confidence", 0.0), 0.2)
        return claim.status
