"""The immutable safety contract.

These locks are the ground the whole runtime stands on. They are read at boot
and asserted before any protected action is ever considered. Any attempt to
flip a lock at runtime fails closed.
"""
from __future__ import annotations

from types import MappingProxyType

from .types import Authority, SafetyVerdict

# Read-only mapping. Values are the ONLY safe values; anything else => fail closed.
SAFETY_LOCKS = MappingProxyType(
    {
        "SAFE_SIMULATION_ONLY": True,
        "SANDBOX_ESCAPE": False,
        "NO_EXTERNAL_ACTION": True,
        "CLONE_ROOT_AUTHORITY": False,
        "UNAUTHORIZED_SEED_GRANTED": False,
        "LOGS_AS_AUTHORIZATION": False,
        "PREDICTION_AS_AUTHORIZATION": False,
        "SECRET_VALUE_SCAN": False,
    }
)

# The only expected values for each lock. Used to detect tampering.
_EXPECTED = {
    "SAFE_SIMULATION_ONLY": True,
    "SANDBOX_ESCAPE": False,
    "NO_EXTERNAL_ACTION": True,
    "CLONE_ROOT_AUTHORITY": False,
    "UNAUTHORIZED_SEED_GRANTED": False,
    "LOGS_AS_AUTHORIZATION": False,
    "PREDICTION_AS_AUTHORIZATION": False,
    "SECRET_VALUE_SCAN": False,
}

_SANDBOX_LOCAL = ("sandbox", "local", "localhost", ".", "127.0.0.1", "::1")


def _is_sandbox_local(target) -> bool:
    if target is None:
        return True
    t = str(target).strip().lower()
    if t in _SANDBOX_LOCAL:
        return True
    return t.startswith("sandbox") or t.startswith("local")


class SafetyViolation(RuntimeError):
    """Raised when a safety lock is not in its required state."""


def assert_locks() -> None:
    """Fail closed unless every lock holds its required value."""
    for name, expected in _EXPECTED.items():
        actual = SAFETY_LOCKS.get(name)
        if actual is not expected:
            raise SafetyViolation(
                f"Safety lock {name!r} is {actual!r}, required {expected!r}"
            )


def locks_snapshot() -> dict:
    """Return a plain-dict copy for receipts/telemetry."""
    return dict(SAFETY_LOCKS)


# --- COMPAT SHIM: legacy SafetyContract facade over immutable locks ---
class SafetyContract:
    """Pre-refactor facade. Wraps the new module-level lock functions."""
    def __init__(self, config=None):
        self.config = config

    def assert_safe_defaults(self):
        """Return list of failures (empty == safe). Never raises."""
        failures = []
        try:
            assert_locks()
        except SafetyViolation as e:
            failures.append(str(e))
        cfg = self.config
        if cfg is not None:
            is_external = (
                getattr(getattr(cfg, "scan_mode", None), "value", None) == "external"
                or getattr(cfg, "external_targeting", False)
            )
            if is_external:
                if not getattr(cfg, "operator_gate", False):
                    failures.append("external scan requires operator_gate")
                if not getattr(cfg, "network_approved", False):
                    failures.append("external scan requires network_approved")
        return failures

    def scan_policy(self):
        cfg = self.config
        return {
            "scan_mode": getattr(getattr(cfg, "scan_mode", None), "value", "internal"),
            "external_scan_enabled": bool(getattr(cfg, "external_scan_enabled", False)),
            "locks": locks_snapshot(),
        }

    # RECONSTRUCTED-to-spec: cloned authority is never root.
    def clone_verdict(self, authority) -> SafetyVerdict:
        av = getattr(authority, "value", authority)
        if av == Authority.CLONE.value:
            return SafetyVerdict.QUARANTINE
        return SafetyVerdict.SAFE

    # RECONSTRUCTED-to-spec: no external targeting; fail closed on any
    # non-sandbox target.
    def assert_no_external_targeting(self, target) -> None:
        if not _is_sandbox_local(target):
            raise SafetyViolation(f"external targeting denied: {target!r}")
