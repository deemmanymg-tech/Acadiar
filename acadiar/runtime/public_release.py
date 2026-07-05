"""ACADIAR v16.31 public release gate."""
from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Mapping

from .external_evidence_gates import audit_external_evidence
from .model_fusion import audit_fusion_readiness
from .saas_release import audit_saas_release_readiness

VERSION = "v16.31-public-release"


@dataclass(frozen=True)
class PublicReleaseAudit:
    version: str
    saas_release_candidate: bool
    fusion_release_candidate: bool
    external_validation_passed: bool
    production_deployment_validated: bool
    public_release_candidate_today: bool
    public_production_ready_today: bool
    production_claim_allowed: bool
    status: str

    def to_dict(self) -> dict[str, Any]:
        return self.__dict__.copy()


def audit_public_release(
    saas_artifacts: Mapping[str, Mapping[str, Any]] | None,
    external_evidence: Mapping[str, Mapping[str, Any]] | None = None,
    *,
    provider_credentials_supplied: bool = False,
    live_provider_calls_verified: bool = False,
    production_deployment_validated: bool = False,
) -> PublicReleaseAudit:
    external = audit_external_evidence(external_evidence or {})
    saas = audit_saas_release_readiness(
        saas_artifacts or {},
        external_evidence or {},
        production_deployment_validated=production_deployment_validated,
    )
    fusion = audit_fusion_readiness(
        provider_credentials_supplied=provider_credentials_supplied,
        live_provider_calls_verified=live_provider_calls_verified,
        production_deployment_validated=production_deployment_validated,
        external_validation_passed=external.all_external_evidence_gates_passed,
    )
    release_candidate = saas.saas_release_candidate and fusion.public_release_candidate_today
    production_ready = (
        release_candidate
        and external.all_external_evidence_gates_passed
        and provider_credentials_supplied
        and live_provider_calls_verified
        and production_deployment_validated
    )
    if production_ready:
        status = "PUBLIC_PRODUCTION_READY"
    elif release_candidate:
        status = "PUBLIC_RELEASE_CANDIDATE_EXTERNAL_PROVIDER_DEPLOYMENT_REQUIRED"
    else:
        status = "PUBLIC_RELEASE_BLOCKED"
    return PublicReleaseAudit(
        version=VERSION,
        saas_release_candidate=saas.saas_release_candidate,
        fusion_release_candidate=fusion.public_release_candidate_today,
        external_validation_passed=external.all_external_evidence_gates_passed,
        production_deployment_validated=production_deployment_validated,
        public_release_candidate_today=release_candidate,
        public_production_ready_today=production_ready,
        production_claim_allowed=production_ready,
        status=status,
    )
