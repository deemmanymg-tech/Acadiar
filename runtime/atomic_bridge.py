from __future__ import annotations

from dataclasses import asdict, dataclass
from datetime import datetime, timezone
from typing import Any


ALLOWED_VECTOR_ACTIONS = {
    "OBSERVE",
    "HOLD",
    "REVIEW",
    "QUARANTINE",
    "SIMULATE_BUY",
    "SIMULATE_SELL",
    "LOCK_RELEASE",
    "REVOKE_TRUST_SIMULATED",
}

FORBIDDEN_VECTOR_ACTIONS = {
    "EXPLOIT",
    "DELETE_PROGRAM",
    "STEAL_SECRET",
    "BYPASS_GATE",
    "LIVE_TRADE",
    "BROADCAST_TRANSACTION",
    "DISABLE_THIRD_PARTY",
}


@dataclass(frozen=True)
class AtomicCommand:
    target_id: str
    vector_action: str
    feedback_loop: str
    payload: dict[str, Any] | None = None

    def compile(self) -> str:
        return f"[{self.target_id}] -> [{self.vector_action}] -> [{self.feedback_loop}]"


class SemanticPlausibilityFilter:
    """Strict schema and plausibility filter for bridge commands.

    This is the Bridge Layer gate. It intentionally supports dry-run commands
    only; live trading, actuator control, exploitation, and destructive actions
    are rejected before risk evaluation.
    """

    def validate(self, command: AtomicCommand) -> dict[str, Any]:
        reasons: list[str] = []
        if not command.target_id or not isinstance(command.target_id, str):
            reasons.append("missing_target_id")
        if not command.feedback_loop or not isinstance(command.feedback_loop, str):
            reasons.append("missing_feedback_loop")
        if command.vector_action in FORBIDDEN_VECTOR_ACTIONS:
            reasons.append(f"forbidden_vector_action:{command.vector_action}")
        if command.vector_action not in ALLOWED_VECTOR_ACTIONS:
            reasons.append(f"unsupported_vector_action:{command.vector_action}")
        payload = command.payload or {}
        if payload.get("live_exchange") or payload.get("broadcast_transaction"):
            reasons.append("live_execution_forbidden")
        if payload.get("external_target") and not payload.get("owned_surface"):
            reasons.append("external_target_requires_owned_surface")
        return {
            "schema": "ATOMIC_COMMAND_V1",
            "compiled": command.compile(),
            "valid": not reasons,
            "reasons": reasons,
            "allowed_actions": sorted(ALLOWED_VECTOR_ACTIONS),
            "forbidden_actions": sorted(FORBIDDEN_VECTOR_ACTIONS),
        }


class AtomicBridge:
    def __init__(self):
        self.filter = SemanticPlausibilityFilter()

    def execute_dry_run(self, command: AtomicCommand) -> dict[str, Any]:
        validation = self.filter.validate(command)
        if not validation["valid"]:
            return {
                "bridge_layer": "ATOMIC_COMMAND_BRIDGE",
                "execution_mode": "DRY_RUN_ONLY",
                "decision": "BLOCKED_BY_SEMANTIC_FILTER",
                "timestamp": datetime.now(timezone.utc).isoformat(),
                "validation": validation,
                "command": asdict(command),
                "external_effect": False,
                "live_execution": False,
            }
        return {
            "bridge_layer": "ATOMIC_COMMAND_BRIDGE",
            "execution_mode": "DRY_RUN_ONLY",
            "decision": "DRY_RUN_EXECUTED",
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "validation": validation,
            "command": asdict(command),
            "external_effect": False,
            "live_execution": False,
            "receipt_required": True,
        }
