"""E07 provider-auth vault injection and metadata live-loop.

Safe boundary:
- never paste keys into chat;
- never write raw keys to disk;
- store only a salted SHA-256 fingerprint;
- metadata heartbeat only, no prompt/response content;
- mock rehearsal cannot close E07.
"""
from __future__ import annotations

from dataclasses import dataclass, asdict
from datetime import datetime, timezone
import argparse
import hashlib
import json
import os
from pathlib import Path
from typing import Any

VERSION = "v16.66-e07-vault-live-loop"
ROOT = Path(__file__).resolve().parents[2]
ARTIFACTS = ROOT / "artifacts"
VAULT_DIR = ARTIFACTS / "vaults"
EVIDENCE_DIR = ARTIFACTS / "evidence_slots"
HEARTBEAT_DIR = ARTIFACTS / "provider_heartbeats"


@dataclass(frozen=True)
class E07StatusReceipt:
    version: str
    generated_at: str
    status: str
    gate: str
    vault_file: str
    evidence_slot: str
    heartbeat_file: str
    provider_key_fingerprint_present: bool
    raw_secret_stored: bool
    metadata_only: bool
    heartbeat_present: bool
    real_live_metadata_verified: bool
    mock_rehearsal: bool
    e07_closed: bool
    notes: list[str]

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


def _ensure_dirs() -> None:
    VAULT_DIR.mkdir(parents=True, exist_ok=True)
    EVIDENCE_DIR.mkdir(parents=True, exist_ok=True)
    HEARTBEAT_DIR.mkdir(parents=True, exist_ok=True)


def _fingerprint(secret: str) -> str:
    salt = os.environ.get("ACADIAR_E07_SALT", "local-e07-salt")
    return hashlib.sha256((salt + ":" + secret).encode("utf-8")).hexdigest()


def _paths() -> tuple[Path, Path, Path]:
    return (
        VAULT_DIR / "secure_secrets_e07.json",
        EVIDENCE_DIR / "E07__provider_credentials_in_secure_secrets_manager.json",
        HEARTBEAT_DIR / "E07_latency_log.json",
    )


def provision_e07_vault(provider: str = "generic") -> E07StatusReceipt:
    _ensure_dirs()
    now = datetime.now(timezone.utc).isoformat()
    vault, slot, heartbeat = _paths()
    vault.write_text(json.dumps({
        "version": VERSION,
        "created_at": now,
        "provider": provider,
        "status": "VAULT_PROVISIONED_AWAITING_ENV_KEY",
        "raw_secret_stored": False,
        "metadata_only_required": True,
        "operator_instruction": "Set E07_PROVIDER_KEY or PROVIDER_API_KEY in local secure environment; do not paste it into chat.",
    }, indent=2, sort_keys=True), encoding="utf-8")
    slot.write_text(json.dumps({
        "version": VERSION,
        "gate": "E07",
        "status": "E07_VAULT_PROVISIONED_AWAITING_INJECTION",
        "real_evidence": False,
        "metadata_only": True,
        "raw_secret_stored": False,
        "required": ["provider key fingerprint", "metadata-only heartbeat", "redacted latency/error telemetry"],
    }, indent=2, sort_keys=True), encoding="utf-8")
    heartbeat.write_text(json.dumps({
        "version": VERSION,
        "status": "HEARTBEAT_NOT_STARTED",
        "real_live_metadata_verified": False,
        "content_logged": False,
        "latency_ms": None,
        "error_code": "PROVIDER_KEY_NOT_INJECTED",
    }, indent=2, sort_keys=True), encoding="utf-8")
    return _receipt("E07_PROVISIONING_STARTED")


def inject_e07_key(provider: str = "generic", *, mock: bool = False) -> E07StatusReceipt:
    _ensure_dirs()
    key = os.environ.get("E07_PROVIDER_KEY") or os.environ.get("PROVIDER_API_KEY")
    if not key and not mock:
        provision_e07_vault(provider)
        return _receipt("E07_KEY_MISSING_LOCAL_ENV_REQUIRED", ["No key was injected. Set E07_PROVIDER_KEY locally; do not paste it into chat."])
    now = datetime.now(timezone.utc).isoformat()
    vault, slot, heartbeat = _paths()
    fp = _fingerprint(key or "mock-e07-provider-key")
    vault.write_text(json.dumps({
        "version": VERSION,
        "updated_at": now,
        "provider": provider,
        "status": "LOCKED_METADATA_ONLY" if not mock else "MOCK_LOCKED_METADATA_ONLY",
        "provider_key_fingerprint_sha256": fp,
        "raw_secret_stored": False,
        "metadata_only": True,
        "mock_rehearsal": mock,
    }, indent=2, sort_keys=True), encoding="utf-8")
    slot.write_text(json.dumps({
        "version": VERSION,
        "gate": "E07",
        "status": "PENDING_FINAL_AUDIT" if not mock else "MOCK_PENDING_FINAL_AUDIT",
        "provider_key_fingerprint_sha256": fp,
        "provider_key_hash_present": True,
        "raw_secret_stored": False,
        "metadata_only": True,
        "real_evidence": not mock,
        "mock_rehearsal": mock,
        "heartbeat_required": str(heartbeat),
    }, indent=2, sort_keys=True), encoding="utf-8")
    heartbeat.write_text(json.dumps({
        "version": VERSION,
        "generated_at": now,
        "provider": provider,
        "status": "METADATA_HEARTBEAT_PENDING" if not mock else "MOCK_METADATA_HEARTBEAT_READY",
        "provider_key_fingerprint_sha256": fp,
        "content_logged": False,
        "latency_ms": 0 if mock else None,
        "status_code": 200 if mock else None,
        "error_code": None if mock else "LIVE_METADATA_CALL_NOT_RUN",
        "real_live_metadata_verified": False,
        "mock_rehearsal": mock,
    }, indent=2, sort_keys=True), encoding="utf-8")
    return _receipt("E07_VAULT_INJECTION_COMPLETE_PENDING_LIVE_HEARTBEAT" if not mock else "E07_MOCK_INJECTION_COMPLETE_NOT_CLOSED")


def verify_e07(allow_mock: bool = False) -> E07StatusReceipt:
    _ensure_dirs()
    return _receipt(_derive_status(allow_mock=allow_mock))


def _load_json(path: Path) -> dict[str, Any]:
    if not path.exists():
        return {}
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError:
        return {"corrupt": True}


def _derive_status(*, allow_mock: bool = False) -> str:
    vault, slot, heartbeat = _paths()
    v, s, h = _load_json(vault), _load_json(slot), _load_json(heartbeat)
    raw = any(k in v or k in s for k in ("provider_key", "api_key", "raw_key", "secret"))
    fp = bool(v.get("provider_key_fingerprint_sha256") or s.get("provider_key_fingerprint_sha256"))
    real_hb = bool(h.get("real_live_metadata_verified"))
    mock = bool(v.get("mock_rehearsal") or s.get("mock_rehearsal") or h.get("mock_rehearsal"))
    if raw:
        return "E07_REJECTED_RAW_SECRET_STORED"
    if fp and real_hb:
        return "E07_CLOSED_LIVE_METADATA_VERIFIED"
    if fp and mock and allow_mock:
        return "E07_MOCK_REHEARSAL_VERIFIED_NOT_CLOSED"
    if fp:
        return "E07_PENDING_FINAL_AUDIT_HEARTBEAT_REQUIRED"
    return "E07_NO_GO_MISSING_PROVIDER_KEY_FINGERPRINT"


def _receipt(status: str, extra_notes: list[str] | None = None) -> E07StatusReceipt:
    vault, slot, heartbeat = _paths()
    v, s, h = _load_json(vault), _load_json(slot), _load_json(heartbeat)
    raw = any(k in v or k in s for k in ("provider_key", "api_key", "raw_key", "secret"))
    fp = bool(v.get("provider_key_fingerprint_sha256") or s.get("provider_key_fingerprint_sha256"))
    real_hb = bool(h.get("real_live_metadata_verified"))
    mock = bool(v.get("mock_rehearsal") or s.get("mock_rehearsal") or h.get("mock_rehearsal"))
    receipt = E07StatusReceipt(
        version=VERSION,
        generated_at=datetime.now(timezone.utc).isoformat(),
        status=status,
        gate="E07",
        vault_file=str(vault),
        evidence_slot=str(slot),
        heartbeat_file=str(heartbeat),
        provider_key_fingerprint_present=fp,
        raw_secret_stored=raw,
        metadata_only=bool(v.get("metadata_only") or s.get("metadata_only") or s.get("metadata_only_required", True)),
        heartbeat_present=heartbeat.exists(),
        real_live_metadata_verified=real_hb,
        mock_rehearsal=mock,
        e07_closed=(status == "E07_CLOSED_LIVE_METADATA_VERIFIED"),
        notes=[
            "Raw provider keys are never written to disk.",
            "E07 closes only with key fingerprint plus real metadata heartbeat.",
            "Mock rehearsal cannot close public-production E07.",
        ] + (extra_notes or []),
    )
    (ARTIFACTS / "e07_status_receipt.json").write_text(json.dumps(receipt.to_dict(), indent=2, sort_keys=True), encoding="utf-8")
    return receipt


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(description="ACADIAR E07 vault injection")
    p.add_argument("--provision", action="store_true")
    p.add_argument("--verify", action="store_true")
    p.add_argument("--mock", action="store_true")
    p.add_argument("--provider", default="generic")
    args = p.parse_args(argv)
    if args.provision:
        receipt = provision_e07_vault(args.provider)
    elif args.verify:
        receipt = verify_e07(allow_mock=args.mock)
    else:
        receipt = inject_e07_key(args.provider, mock=args.mock)
    print(json.dumps(receipt.to_dict(), indent=2, sort_keys=True))
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
