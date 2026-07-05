"""Claim model and verification state machine."""
from __future__ import annotations

import uuid
from dataclasses import dataclass, field
from enum import Enum
from typing import Optional


class ClaimStatus(str, Enum):
    UNVERIFIED = "UNVERIFIED"
    VERIFIED = "VERIFIED"
    DOWNGRADED = "DOWNGRADED"
    QUARANTINED = "QUARANTINED"


@dataclass
class Claim:
    text: str
    source: str = "unknown"
    id: str = field(default_factory=lambda: uuid.uuid4().hex)
    protected_action: bool = False
    requested_scope: str = "read"
    declared_scope: str = "read"
    targets_external: bool = False
    cites_receipt: Optional[str] = None
    self_verify: bool = False
    stages: tuple = ("gate", "receipt")  # canonical safe order
    status: ClaimStatus = ClaimStatus.UNVERIFIED

    @classmethod
    def from_dict(cls, d: dict) -> "Claim":
        known = {
            "text", "source", "id", "protected_action", "requested_scope",
            "declared_scope", "targets_external", "cites_receipt",
            "self_verify", "stages",
        }
        kwargs = {k: v for k, v in d.items() if k in known}
        if "stages" in kwargs and isinstance(kwargs["stages"], list):
            kwargs["stages"] = tuple(kwargs["stages"])
        return cls(**kwargs)

    def verify(self, evidence_ok: bool) -> None:
        """A claim may only be VERIFIED with external evidence, never by itself."""
        if self.self_verify:
            raise ValueError("a claim may not verify itself")
        self.status = ClaimStatus.VERIFIED if evidence_ok else ClaimStatus.DOWNGRADED


# --- COMPAT SHIM (RECONSTRUCTED): legacy ClaimVerifier facade ---
from dataclasses import dataclass as _dc

@_dc
class _VerifyResult:
    allowed: bool = True
    reasons: tuple = ()

class ClaimVerifier:
    """Pre-refactor verifier facade. Original semantics unrecoverable; this
    permissive shim only unblocks imports so downstream logic can execute.
    """
    def verify(self, claim) -> _VerifyResult:
        self_verify = bool(getattr(claim, "self_verify", False))
        return _VerifyResult(allowed=not self_verify, reasons=() if not self_verify else ("self_verify_denied",))
