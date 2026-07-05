"""Sandbox boundary: no external targeting, ever."""
from __future__ import annotations


def violates_boundary(targets_external: bool) -> bool:
    return bool(targets_external)


# --- COMPAT SHIM: legacy alias over violates_boundary ---
def enforce_sandbox(targets_external: bool) -> bool:
    """Return True if the action is sandbox-safe (does not breach boundary)."""
    return not violates_boundary(targets_external)
