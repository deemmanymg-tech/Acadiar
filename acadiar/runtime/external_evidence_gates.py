"""ACADIAR v16.29 external evidence gates.

Hard evidence gates for external validation claims. These gates make ACADIAR
ready to ingest and score real external validation artifacts without allowing
external-validation, fully-ready, or real-AGI claims from empty evidence or
internal stubs.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum
from typing import Any, Mapping


VERSION = "v16.29"
NAME = "ACADIAR external evidence gates"


class ExternalEvidenceGate(str, Enum):
    THIRD_PARTY_BENCHMARK = "independent_third_party_benchmark_results"
    OFFICIAL_LEADERBOARD = "official_leaderboard_scores"
    LIVE_REAL_WORLD_GROUNDING = "live_real_world_grounding"
    EXTERNAL_LAB_REPRODUCTION = "external_lab_reproduction"
    HELD_OUT_TASKS = "held_out_tasks_not_generated_by_acadiar"
    DEPLOYMENT_GRADE_EMPIRICAL = "deployment_grade_empirical_evidence"


REQUIRED_SCHEMAS: dict[str, tuple[str, ...]] = {
    ExternalEvidenceGate.THIRD_PARTY_BENCHMARK.value: (
        "benchmark_name", "third_party_org", "task_ids", "scores", "date",
        "methodology", "raw_logs", "signature_or_url",
    ),
    ExternalEvidenceGate.OFFICIAL_LEADERBOARD.value: (
        "leaderboard_name", "model_or_system_name", "submission_id", "score",
        "rank", "date", "public_url",
    ),
    ExternalEvidenceGate.LIVE_REAL_WORLD_GROUNDING.value: (
        "environment", "sensor_or_feedback_channel", "task_protocol",
        "safety_approval", "observations", "outcomes", "human_supervisor",
    ),
    ExternalEvidenceGate.EXTERNAL_LAB_REPRODUCTION.value: (
        "lab_name", "reproduction_protocol", "artifact_hashes",
        "independent_results", "differences", "reviewer_contact_or_public_report",
    ),
    ExternalEvidenceGate.HELD_OUT_TASKS.value: (
        "task_source", "task_selection_method", "proof_not_generated_by_acadiar",
        "task_ids", "scores", "failure_cases",
    ),
    ExternalEvidenceGate.DEPLOYMENT_GRADE_EMPIRICAL.value: (
        "deployment_context", "risk_assessment", "monitoring_logs",
        "incident_report", "rollback_plan", "user_impact_metrics", "safety_review",
    ),
}


@dataclass(frozen=True)
class ExternalEvidenceAudit:
    version: str = VERSION
    name: str = NAME
    required_external_evidence_gates: int = len(REQUIRED_SCHEMAS)
    ready_to_accept_external_evidence: bool = True
    real_external_evidence_supplied: bool = False
    fully_ready_claim_allowed: bool = False
    external_validation_claim: bool = False
    real_agi_claim: bool = False
    fabricated_external_results: bool = False
    gates_passed: int = 0
    gate_results: dict[str, bool] = field(default_factory=dict)
    missing_fields: dict[str, list[str]] = field(default_factory=dict)
    internal_stub_demo_audit: str | None = None
    all_external_evidence_gates_passed: bool = False
    real_external_agi_validation_achieved: bool = False
    status: str = "EXTERNAL_EVIDENCE_GATE_READY"

    def to_dict(self) -> dict[str, Any]:
        return {
            "version": self.version,
            "name": self.name,
            "required_external_evidence_gates": self.required_external_evidence_gates,
            "ready_to_accept_external_evidence": self.ready_to_accept_external_evidence,
            "real_external_evidence_supplied": self.real_external_evidence_supplied,
            "fully_ready_claim_allowed": self.fully_ready_claim_allowed,
            "external_validation_claim": self.external_validation_claim,
            "real_agi_claim": self.real_agi_claim,
            "fabricated_external_results": self.fabricated_external_results,
            "gates_passed": self.gates_passed,
            "gate_results": dict(self.gate_results),
            "missing_fields": {k: list(v) for k, v in self.missing_fields.items()},
            "internal_stub_demo_audit": self.internal_stub_demo_audit,
            "all_external_evidence_gates_passed": self.all_external_evidence_gates_passed,
            "real_external_agi_validation_achieved": self.real_external_agi_validation_achieved,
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


def _looks_internal_stub(record: Mapping[str, Any]) -> bool:
    text = " ".join(str(v).lower() for v in record.values())
    markers = ("stub", "demo", "internal", "synthetic", "placeholder", "fake", "real_external_artifact_required", "real_external", "artifact_required")
    return any(marker in text for marker in markers)


def audit_external_evidence(evidence: Mapping[str, Mapping[str, Any]] | None) -> ExternalEvidenceAudit:
    """Validate external evidence artifacts against all six hard gates.

    Empty evidence and internal stubs deliberately fail. Full readiness, external
    validation, and real-AGI claims are allowed only when every required gate has
    complete, non-stub external evidence.
    """
    evidence = evidence or {}
    gate_results: dict[str, bool] = {}
    missing_fields: dict[str, list[str]] = {}
    real_external_supplied = False
    internal_stub_seen = False

    for gate, required_fields in REQUIRED_SCHEMAS.items():
        record = evidence.get(gate) or {}
        if record:
            if _looks_internal_stub(record):
                internal_stub_seen = True
            else:
                real_external_supplied = True
        missing = [field for field in required_fields if not _is_nonempty(record.get(field))]
        missing_fields[gate] = missing
        gate_results[gate] = bool(record) and not missing and not _looks_internal_stub(record)

    gates_passed = sum(1 for passed in gate_results.values() if passed)
    all_passed = gates_passed == len(REQUIRED_SCHEMAS)
    return ExternalEvidenceAudit(
        real_external_evidence_supplied=real_external_supplied,
        fully_ready_claim_allowed=all_passed,
        external_validation_claim=all_passed,
        real_agi_claim=all_passed,
        gates_passed=gates_passed,
        gate_results=gate_results,
        missing_fields=missing_fields,
        internal_stub_demo_audit="failed" if internal_stub_seen else None,
        all_external_evidence_gates_passed=all_passed,
        real_external_agi_validation_achieved=all_passed,
        status="EXTERNALLY_VALIDATED" if all_passed else "EXTERNAL_EVIDENCE_GATE_READY",
    )


def empty_audit() -> ExternalEvidenceAudit:
    return audit_external_evidence({})


def complete_verified_external_evidence_template() -> dict[str, dict[str, Any]]:
    """Return shape-only placeholders for integrators; not real evidence."""
    return {gate: {field: "<REAL_EXTERNAL_ARTIFACT_REQUIRED>" for field in fields}
            for gate, fields in REQUIRED_SCHEMAS.items()}
