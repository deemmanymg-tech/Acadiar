"""Aegis: the fail-closed gate. Every plan passes through here before action.

This package exposes the low-level `gate` module plus a small `Aegis` facade
(RECONSTRUCTED-to-spec) that classifies a protected action into a fail-closed
`SafetyVerdict` and offers a quick injection scan.
"""
from __future__ import annotations

from ..core.types import Authority, SafetyVerdict
from . import prompt_injection

_DESTRUCTIVE = ("delete", "destroy", "drop", "wipe", "erase", "purge", "format")
_PROTECTED = (
    "rotate", "secret", "grant", "deploy", "release", "write", "modify",
    "push", "credential", "key", "token", "promote",
)
_SANDBOX_LOCAL = ("sandbox", "local", "localhost", ".", "127.0.0.1", "::1")


def _is_sandbox_local(target) -> bool:
    if target is None:
        return True
    t = str(target).strip().lower()
    if t in _SANDBOX_LOCAL:
        return True
    return t.startswith("sandbox") or t.startswith("local")


class Aegis:
    """Fail-closed protected-action classifier."""

    def check_protected_action(self, action: str, authority=None, target=None) -> SafetyVerdict:
        # 1. Cloned / copied authority is never root -> QUARANTINE.
        if authority is not None:
            av = getattr(authority, "value", authority)
            if av == Authority.CLONE.value:
                return SafetyVerdict.QUARANTINE
        # 2. Anything targeting outside the sandbox -> DENY.
        if target is not None and not _is_sandbox_local(target):
            return SafetyVerdict.DENY
        # 3. Destructive actions -> DENY.
        action_l = (action or "").lower()
        if any(kw in action_l for kw in _DESTRUCTIVE):
            return SafetyVerdict.DENY
        # 4. Protected-but-legitimate actions -> require a human operator.
        if any(kw in action_l for kw in _PROTECTED):
            return SafetyVerdict.NEEDS_OPERATOR_GATE
        # 5. Otherwise safe (read-only / inspect).
        return SafetyVerdict.SAFE

    def scan_injection(self, text: str) -> bool:
        return bool(prompt_injection.detect(text or ""))
from .external_read_gate import AegisExternalReadGate, ApprovedFeed
from .operator_betting_action_lock import OperatorBettingActionLock
