"""Sandbox boundary: no external targeting, ever."""
from __future__ import annotations


def violates_boundary(targets_external: bool) -> bool:
    return bool(targets_external)


# Operations that are ALWAYS denied inside the sandbox, in any scan mode.
_ALWAYS_DENIED = (
    "credential_validation",
    "secret_validation",
    "real_payload_execution",
    "payload_execution",
    "arbitrary_code_execution",
)
# Network/external operations, denied unless external scanning is explicitly enabled.
_EXTERNAL_GATED = (
    "external_targeting",
    "http_request",
    "dns_resolution",
    "network",
    "git_fetch",
    "outbound_connection",
)


def enforce_sandbox(event, config=None) -> dict:
    """RECONSTRUCTED-to-spec: evaluate an event map against the sandbox
    boundary and return {allowed, denied, external_scan_enabled}.

    - Secret/payload-execution operations are ALWAYS denied.
    - External/network operations are denied unless external scanning is
      explicitly enabled on the config (external mode + operator gate +
      network approval).
    - A bare bool is treated as the legacy `targets_external` flag.
    """
    if isinstance(event, bool):
        event = {"external_targeting": event}
    event = event or {}
    external_enabled = bool(getattr(config, "external_scan_enabled", False))
    denied = []
    for key, value in event.items():
        if not value:
            continue
        if key in _ALWAYS_DENIED:
            denied.append(key)
        elif key in _EXTERNAL_GATED and not external_enabled:
            denied.append(key)
    return {
        "allowed": len(denied) == 0,
        "denied": denied,
        "external_scan_enabled": external_enabled,
    }
