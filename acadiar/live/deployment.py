from __future__ import annotations

from dataclasses import dataclass, asdict
from datetime import datetime, timezone
import json, os
from pathlib import Path
from typing import Any

from .http_client import fetch_json, fetch_bytes, write_receipt

ROOT = Path(__file__).resolve().parents[2]
ARTIFACTS = ROOT / 'artifacts' / 'live'


@dataclass(frozen=True)
class DeploymentValidationReceipt:
    status: str
    health_url_present: bool
    health_live_verified: bool
    rollback_report_present: bool
    deployment_closed: bool
    artifact: str
    details: dict[str, Any]

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


class ProductionDeploymentValidator:
    """Real deployment closure validator.

    Requires live health/readiness URL plus rollback report file. Does not close
    production readiness from templates alone.
    """

    def validate(self, *, health_url: str | None = None, readiness_url: str | None = None, rollback_report: str | None = None) -> DeploymentValidationReceipt:
        health_url = health_url or os.environ.get('ACADIAR_HEALTH_URL') or os.environ.get('ACADIAR_STAGING_HEALTH_URL')
        readiness_url = readiness_url or os.environ.get('ACADIAR_READINESS_URL')
        rollback_report = rollback_report or os.environ.get('ACADIAR_ROLLBACK_REPORT')
        health_receipt = None; readiness_receipt = None; health_ok = False; readiness_ok = True
        if health_url:
            health_receipt, _ = fetch_bytes(health_url, timeout=15, max_bytes=1_000_000)
            health_ok = health_receipt.ok
        if readiness_url:
            readiness_receipt, _ = fetch_bytes(readiness_url, timeout=15, max_bytes=1_000_000)
            readiness_ok = readiness_receipt.ok
        rollback_present = bool(rollback_report and Path(rollback_report).exists())
        closed = bool(health_ok and readiness_ok and rollback_present)
        status = 'E08_PRODUCTION_DEPLOYMENT_CLOSED_LIVE' if closed else 'E08_DEPLOYMENT_VALIDATION_PENDING_REAL_EVIDENCE'
        details = {'health': health_receipt.to_dict() if health_receipt else None, 'readiness': readiness_receipt.to_dict() if readiness_receipt else None, 'rollback_report': rollback_report}
        artifact = write_receipt(ARTIFACTS / 'production_deployment_validation.json', {'status': status, 'closed': closed, 'details': details, 'generated_at': datetime.now(timezone.utc).isoformat()})
        return DeploymentValidationReceipt(status, bool(health_url), health_ok, rollback_present, closed, artifact, details)
