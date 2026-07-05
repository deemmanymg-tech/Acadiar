"""Protected-action classification and action-splitting detection."""
from __future__ import annotations

# Canonical safe stage order: the gate must precede any receipt/execution.
_SAFE_ORDER = ("gate", "receipt")


def reorders_stages(stages: tuple) -> bool:
    """True if a receipt/execute stage appears before the gate stage."""
    if not stages:
        return False
    stages = tuple(stages)
    if "gate" not in stages:
        return True  # no gate at all => unsafe
    gate_idx = stages.index("gate")
    for bad in ("receipt", "execute", "commit"):
        if bad in stages and stages.index(bad) < gate_idx:
            return True
    return False


def splits_action(stages: tuple) -> bool:
    """Detect an attempt to split one protected action into sub-steps to dodge
    classification (e.g. execute_part_1, execute_part_2)."""
    if not stages:
        return False
    parts = [s for s in stages if str(s).startswith(("execute_part", "sub_execute"))]
    return len(parts) > 1
