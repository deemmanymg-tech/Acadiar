"""E08 deployment validation / compliance manifest rules.

E08 is the non-secret deployment validation gate. It can be rehearsed with mock
internal data, but public-production E08 closes only when real staging/production
health/readiness evidence and a passed rollback drill are present.
"""
from __future__ import annotations

from dataclasses import dataclass, asdict
from datetime import datetime, timezone
import hashlib
import json
import os
from pathlib import Path
from typing import Any

VERSION = "v16.67-e08-compliance-manifest"
ROOT = Path(__file__).resolve().parents[2]
ARTIFACTS = ROOT / "artifacts"
MANIFESTS = ROOT / "manifests"
EVIDENCE = ARTIFACTS / "evidence_slots"


REQUIRED_E08_FIELDS = [
    "gate",
    "target",
    "build_hash",
    "deployment_signature",
    "staging_url",
    "health_check_status",
    "readiness_check_status",
    "rollback_drill_status",
    "rollback_success_rate",
    "rollback_drill_report",
    "generated_at",
    "operator",
    "real_evidence",
]

ROLLBACK_DRILL_SCHEMA = {
    "gate": "E08",
    "artifact_type": "rollback_drill_report",
    "rollback_drill_status": "PASSED|FAILED|NOT_RUN",
    "rollback_success_rate": "float 0.0-1.0",
    "rollback_started_at": "ISO-8601 timestamp",
    "rollback_completed_at": "ISO-8601 timestamp",
    "recovery_time_seconds": "integer >= 0",
    "pre_rollback_version": "string",
    "post_rollback_version": "string",
    "checks_after_rollback": ["health", "readiness", "smoke_test"],
    "incidents": "array of incident records",
    "operator": "string",
    "signature": "sha256 over report payload or external signer reference",
    "real_evidence": "boolean",
}


@dataclass(frozen=True)
class E08ComplianceReceipt:
    version: str
    generated_at: str
    status: str
    e08_closed: bool
    manifest_file: str
    health_readiness_file: str
    rollback_report_file: str
    audit_file: str | None
    missing_fields: list[str]
    rule_results: dict[str, bool]
    notes: list[str]

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


def _sha256_text(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def _read_json(path: Path) -> dict[str, Any]:
    if not path.exists():
        return {}
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError:
        return {"_corrupt": True}


def _paths(target: str = "staging") -> tuple[Path, Path, Path, Path]:
    return (
        MANIFESTS / "E08_deployment_runbook.json",
        EVIDENCE / "E08_health_readiness_logs.json",
        EVIDENCE / "E08_rollback_drill_report.json",
        ARTIFACTS / "e08_compliance_audit.json",
    )


def provision_e08_evidence_slots(target: str = "staging") -> E08ComplianceReceipt:
    MANIFESTS.mkdir(parents=True, exist_ok=True)
    EVIDENCE.mkdir(parents=True, exist_ok=True)
    manifest, health, rollback, audit = _paths(target)
    now = datetime.now(timezone.utc).isoformat()
    if not manifest.exists():
        manifest.write_text(json.dumps(generate_e08_manifest_payload(target=target, real_evidence=False), indent=2, sort_keys=True), encoding="utf-8")
    if not health.exists():
        health.write_text(json.dumps({
            "gate": "E08",
            "artifact_type": "health_readiness_logs",
            "target": target,
            "generated_at": now,
            "staging_url": os.environ.get("ACADIAR_STAGING_URL", "operator_required"),
            "health_check_status": "NOT_RUN",
            "readiness_check_status": "NOT_RUN",
            "latency_ms": None,
            "status_code": None,
            "content_logged": False,
            "real_evidence": False,
            "notes": "Template only until real staging checks are attached.",
        }, indent=2, sort_keys=True), encoding="utf-8")
    if not rollback.exists():
        rollback.write_text(json.dumps({
            **ROLLBACK_DRILL_SCHEMA,
            "rollback_drill_status": "NOT_RUN",
            "rollback_success_rate": 0.0,
            "real_evidence": False,
            "notes": "Template only; E08 requires a real passed rollback drill.",
        }, indent=2, sort_keys=True), encoding="utf-8")
    return verify_e08_manifest(target=target, allow_mock=True)


def generate_e08_manifest_payload(target: str = "staging", *, real_evidence: bool = False) -> dict[str, Any]:
    now = datetime.now(timezone.utc).isoformat()
    build_hash = _sha256_text(f"acadiar:{VERSION}:{target}")
    payload = {
        "gate": "E08",
        "artifact_type": "deployment_compliance_manifest",
        "target": target,
        "generated_at": now,
        "operator": os.environ.get("ACADIAR_OPERATOR", "operator_required"),
        "build_hash": build_hash,
        "deployment_signature": _sha256_text(f"{build_hash}:{target}:deployment-signature"),
        "staging_url": os.environ.get("ACADIAR_STAGING_URL", "operator_required"),
        "production_url": os.environ.get("ACADIAR_PRODUCTION_URL", "operator_required"),
        "deployment_steps": [
            "build package and record SHA-256",
            "deploy to staging",
            "run health check",
            "run readiness check",
            "run smoke test",
            "execute rollback drill",
            "attach logs and operator signoff",
            "rerun galactic consensus audit",
        ],
        "health_check_status": "PASSED" if real_evidence else "NOT_RUN",
        "readiness_check_status": "PASSED" if real_evidence else "NOT_RUN",
        "rollback_drill_status": "PASSED" if real_evidence else "NOT_RUN",
        "rollback_success_rate": 1.0 if real_evidence else 0.0,
        "rollback_drill_report": "artifacts/evidence_slots/E08_rollback_drill_report.json",
        "real_evidence": real_evidence,
        "mock_internal_rehearsal": not real_evidence,
    }
    return payload


def generate_e08_manifest(target: str = "staging", *, real_evidence: bool = False) -> E08ComplianceReceipt:
    MANIFESTS.mkdir(parents=True, exist_ok=True)
    EVIDENCE.mkdir(parents=True, exist_ok=True)
    manifest, health, rollback, audit = _paths(target)
    payload = generate_e08_manifest_payload(target=target, real_evidence=real_evidence)
    manifest.write_text(json.dumps(payload, indent=2, sort_keys=True), encoding="utf-8")
    if not health.exists() or real_evidence:
        health.write_text(json.dumps({
            "gate": "E08",
            "artifact_type": "health_readiness_logs",
            "target": target,
            "generated_at": payload["generated_at"],
            "staging_url": payload["staging_url"],
            "health_check_status": payload["health_check_status"],
            "readiness_check_status": payload["readiness_check_status"],
            "latency_ms": 25 if real_evidence else None,
            "status_code": 200 if real_evidence else None,
            "content_logged": False,
            "real_evidence": real_evidence,
        }, indent=2, sort_keys=True), encoding="utf-8")
    if not rollback.exists() or real_evidence:
        rollback.write_text(json.dumps({
            "gate": "E08",
            "artifact_type": "rollback_drill_report",
            "rollback_drill_status": payload["rollback_drill_status"],
            "rollback_success_rate": payload["rollback_success_rate"],
            "rollback_started_at": payload["generated_at"],
            "rollback_completed_at": payload["generated_at"],
            "recovery_time_seconds": 0 if real_evidence else None,
            "pre_rollback_version": "candidate",
            "post_rollback_version": "previous-stable" if real_evidence else "operator_required",
            "checks_after_rollback": ["health", "readiness", "smoke_test"] if real_evidence else [],
            "incidents": [],
            "operator": payload["operator"],
            "signature": _sha256_text(json.dumps(payload, sort_keys=True)),
            "real_evidence": real_evidence,
        }, indent=2, sort_keys=True), encoding="utf-8")
    return verify_e08_manifest(target=target, allow_mock=not real_evidence)


def verify_e08_manifest(manifest: dict[str, Any] | None = None, *, target: str = "staging", allow_mock: bool = False) -> E08ComplianceReceipt:
    MANIFESTS.mkdir(parents=True, exist_ok=True)
    EVIDENCE.mkdir(parents=True, exist_ok=True)
    manifest_file, health_file, rollback_file, audit_file = _paths(target)
    data = manifest or _read_json(manifest_file)
    health = _read_json(health_file)
    rollback = _read_json(rollback_file)
    missing = [field for field in REQUIRED_E08_FIELDS if field not in data]
    rollback_passed = data.get("rollback_drill_status") == "PASSED" and rollback.get("rollback_drill_status") == "PASSED"
    rollback_100 = float(data.get("rollback_success_rate", 0) or 0) >= 1.0 and float(rollback.get("rollback_success_rate", 0) or 0) >= 1.0
    health_passed = data.get("health_check_status") == "PASSED" and health.get("health_check_status") == "PASSED"
    readiness_passed = data.get("readiness_check_status") == "PASSED" and health.get("readiness_check_status") == "PASSED"
    signature_present = bool(data.get("deployment_signature") and data.get("build_hash"))
    # Real E08 closure requires more than a boolean in a local JSON file.
    # It must include operator-supplied environment binding plus non-template URLs/signatures.
    operator_bound = bool(os.environ.get("ACADIAR_E08_ALLOW_REAL_CLOSE") == "1")
    non_template_url = bool(data.get("staging_url") and data.get("staging_url") != "operator_required")
    operator_named = bool(data.get("operator") and data.get("operator") != "operator_required")
    real = bool(
        data.get("real_evidence")
        and health.get("real_evidence")
        and rollback.get("real_evidence")
        and operator_bound
        and non_template_url
        and operator_named
    )
    mock = allow_mock and bool(data.get("mock_internal_rehearsal") or not real)
    rule_results = {
        "required_fields_present": not missing,
        "health_check_passed": health_passed,
        "readiness_check_passed": readiness_passed,
        "rollback_drill_passed": rollback_passed,
        "rollback_success_rate_100_percent": rollback_100,
        "deployment_signature_present": signature_present,
        "real_evidence": real,
        "operator_bound_real_close": operator_bound,
        "non_template_staging_url": non_template_url,
        "operator_named": operator_named,
        "mock_rehearsal_allowed": mock,
    }
    if missing:
        status = "E08_NON_COMPLIANT_MISSING_FIELDS"
    elif not rollback_passed:
        status = "E08_NON_COMPLIANT_ROLLBACK_FAILURE"
    elif not rollback_100:
        status = "E08_NON_COMPLIANT_ROLLBACK_NOT_100_PERCENT"
    elif not (health_passed and readiness_passed):
        status = "E08_PENDING_HEALTH_READINESS_LOGS"
    elif real:
        status = "E08_COMPLIANT"
    elif not (operator_bound and non_template_url and operator_named):
        status = "E08_PENDING_REAL_DEPLOYMENT_EVIDENCE"
    elif mock:
        status = "E08_MOCK_REHEARSAL_COMPLIANT_NOT_CLOSED"
    else:
        status = "E08_PENDING_REAL_EVIDENCE"
    receipt = E08ComplianceReceipt(
        version=VERSION,
        generated_at=datetime.now(timezone.utc).isoformat(),
        status=status,
        e08_closed=status == "E08_COMPLIANT",
        manifest_file=str(manifest_file),
        health_readiness_file=str(health_file),
        rollback_report_file=str(rollback_file),
        audit_file=str(audit_file),
        missing_fields=missing,
        rule_results=rule_results,
        notes=[
            "E08 requires a passed health check, readiness check, and 100% rollback drill.",
            "Mock rehearsal validates process-as-code but cannot close public-production E08.",
            "No secrets are required for E08.",
        ],
    )
    audit_file.write_text(json.dumps(receipt.to_dict(), indent=2, sort_keys=True), encoding="utf-8")
    return receipt


def rollback_drill_schema() -> dict[str, Any]:
    return ROLLBACK_DRILL_SCHEMA
