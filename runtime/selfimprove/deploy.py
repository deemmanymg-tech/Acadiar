"""DeploymentRequest: the Human Gate.

Turns a validated PatchObject into a pull-request representation and requires a
verified operator signature before anything may merge. The agent process never
holds merge or deploy authority; CI performs the merge only after signature
verification succeeds.

Signature scheme: HMAC-SHA256 over sha256(diff || parent_commit || expires_at)
keyed with an operator secret held OUTSIDE the runtime. This is a real keyed
verification, not a string compare. Binding `expires_at` into the signed payload
gives anti-replay: a signature is valid only for that exact patch AND only until
it expires, and the expiry cannot be altered without invalidating the signature.
(A production deployment would typically use asymmetric operator keys; stdlib-
only Acadiar uses HMAC so it stays dependency-free.)
"""
from __future__ import annotations

import hashlib
import hmac
import time
from typing import Iterable, Optional

from ...core.safety_contract import assert_locks
from .harness import Report
from .patch import PatchObject


class NotValidated(RuntimeError):
    """Raised if a deployment is requested for a patch that did not PASS."""


class DeploymentRequest:
    def __init__(self, patch: PatchObject, report: Report) -> None:
        assert_locks()
        if not report.passed:
            raise NotValidated(
                "only a PASSED validation report may request deployment"
            )
        self.patch = patch
        self.report = report
        self.signature: Optional[str] = None
        self.expires_at: int = 0

    def payload(self, expires_at: int = 0) -> bytes:
        base = f"{self.patch.diff}|{self.patch.parent_commit}|{int(expires_at)}"
        return hashlib.sha256(base.encode("utf-8")).digest()

    @staticmethod
    def sign(payload: bytes, operator_key: bytes) -> str:
        """Helper an operator uses OFF-box to produce a signature."""
        return hmac.new(operator_key, payload, hashlib.sha256).hexdigest()

    def verify(
        self,
        signature: Optional[str],
        allowlisted_keys: Iterable[bytes],
        expires_at: int = 0,
        now: Optional[float] = None,
    ) -> bool:
        # Anti-replay: if an expiry is bound, refuse once it has passed.
        if expires_at:
            current = time.time() if now is None else now
            if current > expires_at:
                return False
        payload = self.payload(expires_at)
        for key in allowlisted_keys:
            expected = self.sign(payload, key)
            if hmac.compare_digest(expected, signature or ""):
                return True
        return False

    def authorize(
        self,
        signature: Optional[str],
        allowlisted_keys: Iterable[bytes],
        expires_at: int = 0,
        now: Optional[float] = None,
    ) -> bool:
        """Attach the signature only if it verifies. Fail closed otherwise."""
        ok = self.verify(signature, allowlisted_keys, expires_at, now)
        self.signature = signature if ok else None
        self.expires_at = int(expires_at) if ok else 0
        return ok

    @property
    def approved(self) -> bool:
        return self.signature is not None

    def open_pull_request(self, git_host=None) -> dict:
        pr = {
            "branch": f"auto/seed-{self.patch.patch_id}",
            "title": f"[seed] improve {self.patch.motivation.get('metric', 'runtime')}",
            "diff": self.patch.diff,
            "evidence": {
                "patch": self.patch.to_dict(),
                "report": self.report.summary(),
            },
            "requires_signature": True,
        }
        if git_host is not None:
            return git_host.open_pr(**pr)
        return pr  # dry-run representation; agent has no merge/deploy authority
