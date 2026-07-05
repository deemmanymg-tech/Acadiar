"""Runtime configuration. Deliberately tiny and dependency-free."""
from __future__ import annotations

import os
from dataclasses import dataclass, field


@dataclass(frozen=True)
class Config:
    evidence_db: str = field(default_factory=lambda: os.environ.get(
        "ACADIAR_EVIDENCE_DB", ":memory:"))
    oracle_online: bool = False  # legacy flag; real online-ness is gated in the gateway
    max_scan_bytes: int = 2_000_000  # Argus per-file read ceiling

    # --- Oracle model gateway (remote, stdlib-only transport) ---
    # The gateway stays OFFLINE unless the operator acknowledges the Gate 2
    # boundary contract AND supplies an API key + endpoint. See
    # acadiar/oracle/model_gateway.py and docs/ORACLE_SETUP.md.
    oracle_provider: str = field(default_factory=lambda: os.environ.get(
        "ACADIAR_ORACLE_PROVIDER", "openai"))
    oracle_endpoint: str = field(default_factory=lambda: os.environ.get(
        "ACADIAR_ORACLE_ENDPOINT", ""))
    oracle_model: str = field(default_factory=lambda: os.environ.get(
        "ACADIAR_ORACLE_MODEL", "gpt-4o-mini"))
    oracle_timeout_s: float = field(default_factory=lambda: float(
        os.environ.get("ACADIAR_ORACLE_TIMEOUT", "30")))
    oracle_max_calls: int = field(default_factory=lambda: int(
        os.environ.get("ACADIAR_ORACLE_MAX_CALLS", "8")))

    @staticmethod
    def load() -> "Config":
        # Env-driven only; no file/network reads at import time.
        return Config()


# --- COMPAT SHIM: legacy scan-mode config (pre-refactor API) ---
from enum import Enum as _Enum

class ScanMode(str, _Enum):
    INTERNAL = "internal"
    EXTERNAL = "external"

@dataclass(frozen=True)
class AcadiarConfig:
    scan_mode: ScanMode = ScanMode.INTERNAL
    operator_gate: bool = False
    network_approved: bool = False
    external_targeting: bool = False

    @property
    def external_scan_enabled(self) -> bool:
        return self.scan_mode == ScanMode.EXTERNAL and self.operator_gate and self.network_approved
