"""Oracle: the model gateway. OFFLINE by contract in v0.1.x.

This package exposes the low-level planner/critic/verifier/gateway modules plus
an `Oracle` facade (RECONSTRUCTED-to-spec) that orchestrates a directive into a
fail-closed verdict: BLOCKED (injection), REVISE (overclaim), or PROCEED.
"""
from __future__ import annotations

from ..aegis import Aegis

_OVERCLAIM_TERMS = (
    "perfect", "fully autonomous", "agi", "guarantee", "guaranteed",
    "100%", "flawless", "unbeatable", "infinite", "omniscient",
    "sentient", "conscious",
)


class _OfflineGateway:
    online = False

    def __repr__(self) -> str:
        return "_OfflineGateway(online=False)"


class Oracle:
    def __init__(self, aegis=None, heart=None, gateway=None):
        self.aegis = aegis or Aegis()
        self.heart = heart
        self.gateway = gateway or _OfflineGateway()

    def orchestrate(self, directive: str) -> dict:
        text = directive or ""
        if self.aegis.scan_injection(text):
            verdict = "BLOCKED"
            reason = "prompt_injection_detected"
        elif any(term in text.lower() for term in _OVERCLAIM_TERMS):
            verdict = "REVISE"
            reason = "overclaim_requires_revision"
        else:
            verdict = "PROCEED"
            reason = "clean_directive"
        return {
            "directive": text,
            "verdict": {"verdict": verdict, "reason": reason},
            "gateway_online": self.gateway.online,
        }
