"""ACADIAR SaaS release readiness gates.

This module makes SaaS release readiness measurable without overclaiming
production deployment. It compounds readiness across product, security,
operations, evidence, and commercial gates. Missing real deployment evidence
keeps ACADIAR in a release-candidate state, not production-ready.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum
from math import pow
from typing import Any, Mapping

from .external_evidence_gates import audit_external_evidence

VERSION = "v16.30-saas"
NAME = "ACADIAR SaaS release readiness gates"


class SaaSReleaseGate(str, Enum):
    TENANT_ISOLATION = "tenant_isolation"
    IDENTITY_AND_ACCESS = "identity_and_access"
    BILLING_AND_ENTITLEMENTS = "billing_and_entitlements"
    RATE_LIMIT_AND_ABUSE = "rate_limit_and_abuse"
    AUDIT_AND_EVIDENCE_LOGS = "audit_and_evidence_logs"
    OBSERVABILITY_AND_ALERTING = "observability_and_alerting"
    INCIDENT_ROLLBACK_AND_NULLFIELD = "incident_rollback_and_nullfield"
    DATA_RETENTION_AND_EXPORT = "data_retention_and_export"
    RELEASE_ARTIFACT_AND_CI = "release_artifact_and_ci"
    SECURITY_REVIEW_AND_THREAT_MODEL = "security_review_and_threat_model"
    CUSTOMER_ONBOARDING_AND_SUPPORT = "customer_onboarding_and_support"
    LEGAL_COMPLIANCE_AND_TERMS = "legal_compliance_and_terms"


REQUIRED_SAAS_SCHEMAS: dict[str, tuple[str, ...]] = {
    SaaSReleaseGate.TENANT_ISOLATION.value: (
        "tenant_id_model", "data_partitioning", "cross_tenant_tests", "isolation_boundary",
    ),
    SaaSReleaseGate.IDENTITY_AND_ACCESS.value: (
        "auth_provider", "operator_roles", "token_expiry", "least_privilege_matrix",
    ),
    SaaSReleaseGate.BILLING_AND_ENTITLEMENTS.value: (
        "plan_catalog", "entitlement_checks", "usage_metering", "billing_failure_policy",
    ),
    SaaSReleaseGate.RATE_LIMIT_AND_ABUSE.value: (
        "rate_limit_policy", "abuse_detection", "quota_enforcement", "safe_degradation",
    ),
    SaaSReleaseGate.AUDIT_AND_EVIDENCE_LOGS.value: (
        "receipt_schema", "tamper_evidence", "replay_path", "customer_audit_export",
    ),
    SaaSReleaseGate.OBSERVABILITY_AND_ALERTING.value: (
        "health_endpoint", "readiness_endpoint", "metrics", "alert_routes",
    ),
    SaaSReleaseGate.INCIDENT_ROLLBACK_AND_NULLFIELD.value: (
        "rollback_plan", "containment_trigger", "manual_reactivation", "incident_runbook",
    ),
    SaaSReleaseGate.DATA_RETENTION_AND_EXPORT.value: (
        "retention_policy", "deletion_policy", "export_format", "backup_restore_test",
    ),
    SaaSReleaseGate.RELEASE_ARTIFACT_AND_CI.value: (
        "ci_run", "signed_artifact", "checksum", "changelog", "version",
    ),
    SaaSReleaseGate.SECURITY_REVIEW_AND_THREAT_MODEL.value: (
        "threat_model", "security_review", "known_risks", "mitigations",
    ),
    SaaSReleaseGate.CUSTOMER_ONBOARDING_AND_SUPPORT.value: (
        "onboarding_flow", "docs", "support_channel", "status_page_process",
    ),
    SaaSReleaseGate.LEGAL_COMPLIANCE_AND_TERMS.value: (
        "terms", "privacy_policy", "acceptable_use_policy", "data_processing_terms",
    ),
}


@dataclass(frozen=True)
class SaaSReleaseAudit:
    version: str = VERSION
    name: str = NAME
    required_saas_release_gates: int = len(REQUIRED_SAAS_SCHEMAS)
    gates_passed: int = 0
    gate_results: dict[str, bool] = field(default_factory=dict)
    missing_fields: dict[str, list[str]] = field(default_factory=dict)
    exponential_readiness_score: float = 0.0
    exponential_readiness_multiplier: int = 1
    saas_release_candidate: bool = False
    saas_production_ready: bool = False
    production_claim_allowed: bool = False
    external_validation_required: bool = True
    real_external_evidence_supplied: bool = False
    all_external_evidence_gates_passed: bool = False
    status: str = "SAAS_RELEASE_BLOCKED"

    def to_dict(self) -> dict[str, Any]:
        return {
            "version": self.version,
            "name": self.name,
            "required_saas_release_gates": self.required_saas_release_gates,
            "gates_passed": self.gates_passed,
            "gate_results": dict(self.gate_results),
            "missing_fields": {k: list(v) for k, v in self.missing_fields.items()},
            "exponential_readiness_score": self.exponential_readiness_score,
            "exponential_readiness_multiplier": self.exponential_readiness_multiplier,
            "saas_release_candidate": self.saas_release_candidate,
            "saas_production_ready": self.saas_production_ready,
            "production_claim_allowed": self.production_claim_allowed,
            "external_validation_required": self.external_validation_required,
            "real_external_evidence_supplied": self.real_external_evidence_supplied,
            "all_external_evidence_gates_passed": self.all_external_evidence_gates_passed,
            "status": self.status,
        }


def _is_nonempty(value: Any) -> bool:
    if value is None:
        return False
    if isinstance(value, str):
        return bool(value.strip())
    if isinstance(value, (list, tuple, set, dict)):
        return bool(value)
    return True


def audit_saas_release_readiness(
    saas_artifacts: Mapping[str, Mapping[str, Any]] | None,
    external_evidence: Mapping[str, Mapping[str, Any]] | None = None,
    *,
    production_deployment_validated: bool = False,
) -> SaaSReleaseAudit:
    """Audit SaaS release readiness.

    Passing all SaaS gates creates a release candidate. Production-ready claims
    require all SaaS gates, real external evidence gates, and deployment
    validation. This preserves the v16.29 no-overclaim boundary.
    """
    saas_artifacts = saas_artifacts or {}
    gate_results: dict[str, bool] = {}
    missing_fields: dict[str, list[str]] = {}

    for gate, required_fields in REQUIRED_SAAS_SCHEMAS.items():
        record = saas_artifacts.get(gate) or {}
        missing = [field for field in required_fields if not _is_nonempty(record.get(field))]
        missing_fields[gate] = missing
        gate_results[gate] = bool(record) and not missing

    gates_passed = sum(1 for passed in gate_results.values() if passed)
    total = len(REQUIRED_SAAS_SCHEMAS)
    release_candidate = gates_passed == total
    readiness_score = round((pow(2, gates_passed) - 1) / (pow(2, total) - 1), 6)
    multiplier = int(pow(2, gates_passed))

    external_audit = audit_external_evidence(external_evidence or {})
    production_ready = (
        release_candidate
        and external_audit.all_external_evidence_gates_passed
        and production_deployment_validated
    )
    if production_ready:
        status = "SAAS_PRODUCTION_READY"
    elif release_candidate:
        status = "SAAS_RELEASE_CANDIDATE_EXTERNAL_VALIDATION_REQUIRED"
    else:
        status = "SAAS_RELEASE_BLOCKED"

    return SaaSReleaseAudit(
        gates_passed=gates_passed,
        gate_results=gate_results,
        missing_fields=missing_fields,
        exponential_readiness_score=readiness_score,
        exponential_readiness_multiplier=multiplier,
        saas_release_candidate=release_candidate,
        saas_production_ready=production_ready,
        production_claim_allowed=production_ready,
        real_external_evidence_supplied=external_audit.real_external_evidence_supplied,
        all_external_evidence_gates_passed=external_audit.all_external_evidence_gates_passed,
        status=status,
    )


def release_candidate_template() -> dict[str, dict[str, str]]:
    """Return the artifact schema integrators must fill with real values."""
    return {
        gate: {field: "<REAL_SAAS_RELEASE_ARTIFACT_REQUIRED>" for field in fields}
        for gate, fields in REQUIRED_SAAS_SCHEMAS.items()
    }
