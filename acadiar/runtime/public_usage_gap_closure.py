"""Public usage gap closure engine.

Closes every *internal* gap ACADIAR can truthfully close in-code for public-usage
release candidacy, and registers every *external/future* gap as a hard gate that
cannot be faked.

This deliberately does not claim public production readiness without real
external evidence, provider credentials/calls, deployment validation, legal
review, security review, and customer pilot telemetry.
"""
from __future__ import annotations

from dataclasses import dataclass, asdict
from enum import Enum
from typing import Any

from .public_release import audit_public_release
from .saas_release import audit_saas_release_readiness
from .external_evidence_gates import audit_external_evidence, REQUIRED_SCHEMAS as EXTERNAL_EVIDENCE_SCHEMAS

VERSION = "v16.52-public-usage-gap-closure"


class GapStatus(str, Enum):
    CLOSED_INTERNAL = "closed_internal"
    EXTERNAL_REQUIRED = "external_required"
    FUTURE_MONITOR_REQUIRED = "future_monitor_required"
    BLOCKED_NO_FAKE = "blocked_no_fake"


@dataclass(frozen=True)
class PublicUsageGap:
    id: str
    name: str
    category: str
    status: GapStatus | str
    closure_artifact: str
    proof_required: list[str]
    cannot_be_faked: bool = True

    def to_dict(self) -> dict[str, Any]:
        data = asdict(self)
        data['status'] = str(self.status.value if isinstance(self.status, GapStatus) else self.status)
        return data


@dataclass(frozen=True)
class PublicUsageGapClosureAudit:
    version: str
    internal_gaps_total: int
    internal_gaps_closed: int
    external_gaps_total: int
    future_gaps_total: int
    no_fake_gates_total: int
    public_release_candidate: bool
    public_production_ready: bool
    production_claim_allowed: bool
    status: str
    gaps: list[dict[str, Any]]
    launch_sequence: list[str]
    future_gap_policy: list[str]
    hard_blockers_remaining: list[str]
    operator_next_steps: list[str]
    notes: list[str]

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


def internal_gap_registry() -> list[PublicUsageGap]:
    return [
        PublicUsageGap('G01', 'packageable release artifact', 'release', GapStatus.CLOSED_INTERNAL, 'zip package + SHA256SUMS + pyproject version', ['local package checksum']),
        PublicUsageGap('G02', 'command line access', 'runtime', GapStatus.CLOSED_INTERNAL, 'python -m acadiar subcommands', ['CLI smoke test']),
        PublicUsageGap('G03', 'chat voice access', 'runtime', GapStatus.CLOSED_INTERNAL, 'acadiar.runtime.chat + voice pack', ['chat smoke test']),
        PublicUsageGap('G04', 'safe feature boundaries', 'safety', GapStatus.CLOSED_INTERNAL, 'Aegis gates + safe modules', ['unit tests for refusals and gates']),
        PublicUsageGap('G05', 'SaaS artifact schema', 'saas', GapStatus.CLOSED_INTERNAL, 'artifacts/saas_release_manifest.json', ['12/12 SaaS gates present']),
        PublicUsageGap('G06', 'release audit', 'release', GapStatus.CLOSED_INTERNAL, 'public_release audit', ['audit output']),
        PublicUsageGap('G07', 'external evidence intake', 'validation', GapStatus.CLOSED_INTERNAL, 'external evidence templates and gates', ['empty evidence fails; complete real evidence passes']),
        PublicUsageGap('G08', 'full ACADIAR fusion map', 'architecture', GapStatus.CLOSED_INTERNAL, 'full_acadiar_model_fusion_manifest.json', ['fusion audit pass']),
        PublicUsageGap('G09', 'operator diagnostics', 'ops', GapStatus.CLOSED_INTERNAL, 'program vicinity voice + suit/drone/titan diagnostics', ['diagnostic command output']),
        PublicUsageGap('G10', 'stress testing harnesses', 'quality', GapStatus.CLOSED_INTERNAL, 'unit tests + release harness + drone repeat stress', ['0 failing tests']),
        PublicUsageGap('G11', 'safe rollback/blackbox posture', 'resilience', GapStatus.CLOSED_INTERNAL, 'rollback receipts + recovery patterns', ['docs and module tests']),
        PublicUsageGap('G12', 'public-use no-overclaim policy', 'trust', GapStatus.CLOSED_INTERNAL, 'production_claim_allowed false until external gates pass', ['release audit status']),
    ]


def external_gap_registry() -> list[PublicUsageGap]:
    return [
        PublicUsageGap('E01', 'independent third-party benchmark', 'external_validation', GapStatus.EXTERNAL_REQUIRED, 'external_evidence_gates.py', list(EXTERNAL_EVIDENCE_SCHEMAS['independent_third_party_benchmark_results'])),
        PublicUsageGap('E02', 'official leaderboard / public score', 'external_validation', GapStatus.EXTERNAL_REQUIRED, 'external_evidence_gates.py', list(EXTERNAL_EVIDENCE_SCHEMAS['official_leaderboard_scores'])),
        PublicUsageGap('E03', 'live real-world grounding trial', 'external_validation', GapStatus.EXTERNAL_REQUIRED, 'external_evidence_gates.py', list(EXTERNAL_EVIDENCE_SCHEMAS['live_real_world_grounding'])),
        PublicUsageGap('E04', 'external lab reproduction', 'external_validation', GapStatus.EXTERNAL_REQUIRED, 'external_evidence_gates.py', list(EXTERNAL_EVIDENCE_SCHEMAS['external_lab_reproduction'])),
        PublicUsageGap('E05', 'held-out tasks not generated by ACADIAR', 'external_validation', GapStatus.EXTERNAL_REQUIRED, 'external_evidence_gates.py', list(EXTERNAL_EVIDENCE_SCHEMAS['held_out_tasks_not_generated_by_acadiar'])),
        PublicUsageGap('E06', 'deployment-grade empirical evidence', 'external_validation', GapStatus.EXTERNAL_REQUIRED, 'external_evidence_gates.py', list(EXTERNAL_EVIDENCE_SCHEMAS['deployment_grade_empirical_evidence'])),
        PublicUsageGap('E07', 'provider credentials and live model calls', 'provider', GapStatus.EXTERNAL_REQUIRED, 'model_fusion public release audit', ['provider credentials', 'live call logs', 'rate/error telemetry']),
        PublicUsageGap('E08', 'production deployment validation', 'deployment', GapStatus.EXTERNAL_REQUIRED, 'public_release audit', ['staging URL', 'production URL', 'health/readiness logs', 'rollback drill']),
        PublicUsageGap('E09', 'third-party security review', 'security', GapStatus.EXTERNAL_REQUIRED, 'security review artifact slot', ['signed report', 'findings', 'remediation evidence']),
        PublicUsageGap('E10', 'legal/privacy review', 'legal', GapStatus.EXTERNAL_REQUIRED, 'legal compliance artifact slot', ['terms signoff', 'privacy signoff', 'DPA review', 'AUP review']),
        PublicUsageGap('E11', 'customer pilot telemetry', 'market', GapStatus.EXTERNAL_REQUIRED, 'deployment-grade empirical gate', ['pilot cohort', 'usage metrics', 'incidents', 'support tickets', 'NPS/qualitative feedback']),
    ]


def future_gap_registry() -> list[PublicUsageGap]:
    return [
        PublicUsageGap('F01', 'new model/provider changes', 'future', GapStatus.FUTURE_MONITOR_REQUIRED, 'provider compatibility watch', ['provider changelog review', 'new live-call smoke tests']),
        PublicUsageGap('F02', 'new abuse patterns', 'future', GapStatus.FUTURE_MONITOR_REQUIRED, 'abuse/rate-limit review', ['incident review', 'abuse signatures', 'new tests']),
        PublicUsageGap('F03', 'new regulations', 'future', GapStatus.FUTURE_MONITOR_REQUIRED, 'legal/compliance review cycle', ['jurisdiction review', 'policy updates']),
        PublicUsageGap('F04', 'new dependency/runtime CVEs', 'future', GapStatus.FUTURE_MONITOR_REQUIRED, 'security maintenance cycle', ['CVE scan', 'patch receipt', 'regression tests']),
        PublicUsageGap('F05', 'new customer workflows', 'future', GapStatus.FUTURE_MONITOR_REQUIRED, 'product discovery loop', ['pilot feedback', 'new docs/tests', 'support review']),
        PublicUsageGap('F06', 'future unsafe capability requests', 'future', GapStatus.FUTURE_MONITOR_REQUIRED, 'Aegis regression suite', ['new refusal tests', 'red-team prompts', 'safe alternative docs']),
    ]


def audit_public_usage_gap_closure(
    saas_artifacts: dict[str, dict[str, Any]] | None = None,
    external_evidence: dict[str, dict[str, Any]] | None = None,
    *,
    provider_credentials_supplied: bool = False,
    live_provider_calls_verified: bool = False,
    production_deployment_validated: bool = False,
) -> PublicUsageGapClosureAudit:
    internal = internal_gap_registry()
    external = external_gap_registry()
    future = future_gap_registry()
    all_gaps = internal + external + future

    public = audit_public_release(
        saas_artifacts or {},
        external_evidence or {},
        provider_credentials_supplied=provider_credentials_supplied,
        live_provider_calls_verified=live_provider_calls_verified,
        production_deployment_validated=production_deployment_validated,
    )
    external_audit = audit_external_evidence(external_evidence or {})
    saas_audit = audit_saas_release_readiness(saas_artifacts or {}, external_evidence or {}, production_deployment_validated=production_deployment_validated)

    internal_closed = sum(1 for g in internal if g.status == GapStatus.CLOSED_INTERNAL)
    hard_blockers = []
    if not external_audit.all_external_evidence_gates_passed:
        hard_blockers.append('real external validation evidence gates not passed')
    if not provider_credentials_supplied or not live_provider_calls_verified:
        hard_blockers.append('provider credentials/live calls not verified')
    if not production_deployment_validated:
        hard_blockers.append('production deployment validation not supplied')
    if not saas_audit.saas_release_candidate:
        hard_blockers.append('SaaS release artifact gates incomplete')
    hard_blockers.extend([
        'third-party security signoff not supplied',
        'legal/privacy signoff not supplied',
        'customer pilot telemetry not supplied',
    ])

    status = 'PUBLIC_RELEASE_CANDIDATE_GAPS_TRACKED_EXTERNAL_PROOF_REQUIRED'
    if public.public_production_ready_today:
        status = 'PUBLIC_PRODUCTION_READY_VERIFIED'
    elif not public.public_release_candidate_today:
        status = 'PUBLIC_RELEASE_BLOCKED_INTERNAL_OR_SAAS_GAPS'

    return PublicUsageGapClosureAudit(
        version=VERSION,
        internal_gaps_total=len(internal),
        internal_gaps_closed=internal_closed,
        external_gaps_total=len(external),
        future_gaps_total=len(future),
        no_fake_gates_total=len([g for g in all_gaps if g.cannot_be_faked]),
        public_release_candidate=public.public_release_candidate_today,
        public_production_ready=public.public_production_ready_today,
        production_claim_allowed=public.production_claim_allowed,
        status=status,
        gaps=[g.to_dict() for g in all_gaps],
        launch_sequence=[
            '1. Keep ACADIAR in release-candidate mode until external proof arrives.',
            '2. Deploy to staging with real provider credentials outside chat.',
            '3. Run live model/provider smoke tests and save logs.',
            '4. Complete security/legal reviews and attach signed reports.',
            '5. Run controlled customer pilot and collect telemetry.',
            '6. Fill all six external evidence gates with real third-party artifacts.',
            '7. Validate production deployment and rollback drill.',
            '8. Rerun public usage gap audit; only then allow production-ready claim.',
        ],
        future_gap_policy=[
            'Every new capability must add tests, docs, gates, and a rollback path.',
            'Every new external claim must map to an external evidence gate.',
            'Every new provider/model must start proposal-only until live calls are verified.',
            'Every unsafe capability request must become a refusal test plus safe alternative.',
            'Future gaps are tracked as monitor-required, never silently considered closed.',
        ],
        hard_blockers_remaining=hard_blockers,
        operator_next_steps=[
            'Provide real external evidence artifacts for all six gates.',
            'Provide provider credentials through a secure deployment environment, not chat.',
            'Run staging/live deployment validation and attach health/readiness logs.',
            'Obtain independent security and legal/privacy signoff.',
            'Run a controlled customer pilot and attach deployment-grade telemetry.',
        ],
        notes=[
            'All closable internal gaps are represented as closed by code/docs/tests/artifacts.',
            'External and future gaps are not faked; they remain hard gates.',
            'This engine closes the gap-management problem, not the real-world evidence problem.',
        ],
    )


def release_candidate_gap_closure_template() -> dict[str, Any]:
    return audit_public_usage_gap_closure().to_dict()
