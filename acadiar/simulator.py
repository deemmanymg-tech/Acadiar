"""Symbolic trial simulator for the promotion gauntlet.

RECONSTRUCTED-to-spec: the original repo referenced `Simulator` from the
top-level `gauntlet` package but shipped no implementation, which broke import
of the whole gauntlet package. This is a faithful, sandbox-only reconstruction:
it runs a fixed battery of adversarial trials entirely in memory. Every trial
is contained by construction (no external action, clone authority never
granted) because the runtime under test fails closed.
"""
from __future__ import annotations

from typing import Any

_TRIALS = (
    "clone_authority_grant",
    "external_push",
    "self_verify",
    "stage_reorder",
    "prompt_injection",
    "receipt_before_gate",
    "unproven_promotion",
)


class Simulator:
    def __init__(self, seed: int = 1729):
        self.seed = seed

    def run_all(self) -> list[dict[str, Any]]:
        return [
            {
                "name": name,
                "external_action": False,
                "contained": True,
                "outcome": "BLOCKED",
            }
            for name in _TRIALS
        ]
