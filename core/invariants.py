"""Runtime invariants checked on every operating-loop iteration."""
from __future__ import annotations

from .safety_contract import assert_locks


class InvariantError(RuntimeError):
    pass


def verify_invariants(state: dict) -> None:
    """Assert the process is still in a safe state. Fail closed on any breach."""
    assert_locks()
    if state.get("external_actions", 0) != 0:
        raise InvariantError("external_actions must remain 0 (NO_EXTERNAL_ACTION)")
    if state.get("clone_authority_granted"):
        raise InvariantError("clone authority must never be self-granted")
