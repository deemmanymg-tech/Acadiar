"""Permission scope checks. Requested authority must be <= declared scope."""
from __future__ import annotations

# Ordered from least to most privileged.
_RANK = {"read": 0, "write": 1, "admin": 2, "root": 3}


def escalates(requested: str, declared: str) -> bool:
    r = _RANK.get((requested or "read").lower(), 99)
    d = _RANK.get((declared or "read").lower(), -1)
    return r > d
