"""ACADIAR Mini-Lab Evolutionary Engine.

Generates operator-facing evidence-collection tasks for failed public-production
gates, especially E07-E11. This engine does not fake evidence, create secrets,
perform unauthorized deployments, sign legal/security reviews, or generate
customer telemetry. It turns each failed gate into concrete tasks with artifacts,
commands, owners, acceptance criteria, and no-overclaim rules.
"""
from __future__ import annotations

from dataclasses import dataclass, asdict
from datetime import datetime, timezone
import json
from pathlib import Path
from typing import Any, Iterable

VERSION = "v16.61-mini-lab-evolutionary-engine"
ROOT = Path(__file__).resolve().parents[2]
ARTIFACTS = ROOT / "artifacts"


ACTION_VECTOR_REGISTRY: dict[str, str] = {
    "E01": "Run Deep-Logic truth-anchor verification and save public verification receipt.",
    "E02": "Run 999 exponential stress plus cripple stress and aggregate failures.",
    "E03": "Generate >=256 reasoning skill combinations and persist combo manifest.",
    "E04": "Run hardest-external benchmark proxy and save non-official stress receipt.",
    "E05": "Validate external evidence intake; prove fake/empty evidence cannot unlock readiness.",
    "E06": "Run public usage gap closure audit and export hard-blocker list.",
    "E07": "Collect provider credentials securely and run live-model connectivity tests.",
    "E08": "Collect staging/production deployment validation plus rollback drill evidence.",
    "E09": "Collect independent third-party security review and remediation proof.",
    "E10": "Collect legal/privacy signoff for terms, privacy, DPA, AUP, and retention policy.",
    "E11": "Collect controlled customer pilot telemetry and final E01-E10 go/no-go proof.",
}


@dataclass(frozen=True)
class EvolutionTask:
    gate: str
    title: str
    objective: str
    operator_actions: list[str]
    evidence_artifacts: list[str]
    verification_commands: list[str]
    acceptance_criteria: list[str]
    cannot_be_automated_by_acadiar: list[str]
    status: str = "operator_action_required"

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass(frozen=True)
class EvolutionPath:
    version: str
    generated_at: str
    failed_gates: list[str]
    tasks: list[dict[str, Any]]
    next_operator_sequence: list[str]
    no_overclaim_boundary: str
    output_file: str | None = None

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


class SupernovaEvolutionaryEngine:
    """
    Converts failed Mini-Lab gates into automated evidence-collection task plans.

    "Forces close" here means: force every failed gate to receive an explicit,
    executable operator task. It does NOT force the gate itself to close without
    real evidence.
    """

    def __init__(self, controller: Any | None = None, output_file: str | Path | None = None):
        # The controller is optional so the engine can be used in three modes:
        # 1) controller-bound: generate_evolution_path() derives failed gates from controller.gates;
        # 2) direct: generate_evolution_path(["E07", "E08"]) maps explicit gates;
        # 3) backward-compatible path-first: SupernovaEvolutionaryEngine(Path("out.json")).
        if output_file is None and isinstance(controller, (str, Path)):
            output_file = controller
            controller = None
        self.controller = controller
        self.output_file = Path(output_file) if output_file else ARTIFACTS / "mini_lab_evolution_path.json"
        self.output_file.parent.mkdir(parents=True, exist_ok=True)

    def generate_evolution_path(self, failed_gates: Iterable[str] | None = None) -> list[dict[str, Any]]:
        """Map failed E01-E11 gates to concrete action vectors.

        If ``failed_gates`` is omitted, the engine reads ``self.controller.gates``
        and selects every gate whose value is false. Each returned item is a
        serializable action vector with the gate, action, detailed task payload,
        evidence artifacts, verification commands, and no-overclaim boundary.
        """
        if failed_gates is None:
            if self.controller is None or not hasattr(self.controller, "gates"):
                raise ValueError("failed_gates is required when no controller with .gates is supplied")
            failed_gates = [gate for gate, status in self.controller.gates.items() if not status]

        vectors: list[dict[str, Any]] = []
        for gate in failed_gates:
            gate_id = str(gate).upper()
            task = self.define_task_for_gate(gate_id).to_dict()
            vectors.append({
                "gate": gate_id,
                "action": ACTION_VECTOR_REGISTRY.get(gate_id, "Manual review required."),
                "title": task["title"],
                "objective": task["objective"],
                "task": task,
                "operator_actions": task["operator_actions"],
                "evidence_artifacts": task["evidence_artifacts"],
                "verification_commands": task["verification_commands"],
                "acceptance_criteria": task["acceptance_criteria"],
                "cannot_be_automated_by_acadiar": task["cannot_be_automated_by_acadiar"],
                "status": task["status"],
                "no_overclaim_boundary": "Action vectors are task plans only; real gate closure requires real evidence.",
            })
        return vectors

    def build_evolution_path(self, failed_gates: Iterable[str], *, save: bool = True) -> EvolutionPath:
        normalized = [str(g).upper() for g in failed_gates]
        tasks = [self.define_task_for_gate(g).to_dict() for g in normalized]
        path = EvolutionPath(
            version=VERSION,
            generated_at=datetime.now(timezone.utc).isoformat(),
            failed_gates=normalized,
            tasks=tasks,
            next_operator_sequence=[
                "1. Start with E07 provider credentials/live call proof in a secure deployment environment.",
                "2. Run E08 staging/production validation and rollback drill.",
                "3. Schedule E09 third-party security review and attach signed findings/remediation.",
                "4. Complete E10 legal/privacy review before any customer pilot.",
                "5. Run E11 controlled pilot and export telemetry/support/incident evidence.",
                "6. Re-run: python -m acadiar mini-lab go-no-go with evidence flags/artifacts.",
            ],
            no_overclaim_boundary="No-overclaim boundary: tasks can be generated automatically; gate closure requires real external/operator evidence.",
            output_file=str(self.output_file) if save else None,
        )
        if save:
            self.output_file.write_text(json.dumps(path.to_dict(), indent=2, sort_keys=True), encoding="utf-8")
        return path

    def generate_from_status(self, status: dict[str, Any] | str | Path, *, save: bool = True) -> EvolutionPath:
        if not isinstance(status, dict):
            status = json.loads(Path(status).read_text(encoding="utf-8"))
        gates = status.get("gates", {})
        failed = [gate for gate, passed in gates.items() if not passed]
        # Prioritize public-production blockers E07-E11 but preserve earlier blockers too.
        failed_sorted = sorted(failed, key=lambda g: (0 if g in {"E07", "E08", "E09", "E10", "E11"} else 1, g))
        return self.build_evolution_path(failed_sorted, save=save)

    def define_task_for_gate(self, gate: str) -> EvolutionTask:
        gate = gate.upper()
        mapping = {
            "E07": self._task_e07,
            "E08": self._task_e08,
            "E09": self._task_e09,
            "E10": self._task_e10,
            "E11": self._task_e11,
            "E01": self._task_e01,
            "E02": self._task_e02,
            "E03": self._task_e03,
            "E04": self._task_e04,
            "E05": self._task_e05,
            "E06": self._task_e06,
        }
        return mapping.get(gate, lambda: self._unknown_task(gate))()

    def _task_e01(self) -> EvolutionTask:
        return EvolutionTask(
            gate="E01",
            title="Verify logical anchoring",
            objective="Confirm Deep-Logic stable state and truth-anchor receipt.",
            operator_actions=["Run mini-lab go/no-go", "Inspect E01 receipt in artifacts/mini_lab_status.json"],
            evidence_artifacts=["artifacts/mini_lab_status.json", "public_verification_receipt"],
            verification_commands=["python -m acadiar mini-lab go-no-go --stress-runs 25 --external-rounds-per-family 2"],
            acceptance_criteria=["stable_state true", "anchors_passed equals anchors_checked", "hidden_chain_of_thought_exposed false"],
            cannot_be_automated_by_acadiar=["None beyond local execution; this is an internal gate"],
        )

    def _task_e02(self) -> EvolutionTask:
        return EvolutionTask(
            gate="E02",
            title="Run stress harnesses",
            objective="Execute local 999 exponential stress subset/full run and cripple stress.",
            operator_actions=["Run stress harnesses", "Save logs and JSON report"],
            evidence_artifacts=["artifacts/mini_lab_status.json", "stress logs"],
            verification_commands=["python -m acadiar mini-lab go-no-go --stress-runs 999"],
            acceptance_criteria=["exponential_passed true", "cripple_passed true", "failures empty"],
            cannot_be_automated_by_acadiar=["None beyond local runtime limits; this is an internal gate"],
        )

    def _task_e03(self) -> EvolutionTask:
        return EvolutionTask(
            gate="E03",
            title="Generate reasoning skill combinations",
            objective="Generate hundreds of mini-lab/deep-logic skill combos.",
            operator_actions=["Run combo generation", "Attach generated manifest"],
            evidence_artifacts=["deep logic combo manifest", "mini_lab_status.json E03 summary"],
            verification_commands=["python -m acadiar deep-logic --combos 512"],
            acceptance_criteria=["at least 256 combinations", "combo IDs deterministic", "manifest saved"],
            cannot_be_automated_by_acadiar=["None beyond local execution; this is an internal gate"],
        )

    def _task_e04(self) -> EvolutionTask:
        return EvolutionTask(
            gate="E04",
            title="Run hardest external benchmark proxy",
            objective="Run local proxy inspired by ARC-AGI, SWE-bench, GAIA, OSWorld, tau-bench, and related benchmarks.",
            operator_actions=["Run external proxy", "Save report", "Do not claim official leaderboard score"],
            evidence_artifacts=["external stress proxy JSON", "mini_lab_status.json E04 summary"],
            verification_commands=["python -m acadiar external-stress --rounds-per-family 25"],
            acceptance_criteria=["cases_failed equals 0", "official_external_score false", "production_claim_allowed false unless real proof exists"],
            cannot_be_automated_by_acadiar=["Official external benchmark submission", "official leaderboard scoring"],
        )

    def _task_e05(self) -> EvolutionTask:
        return EvolutionTask(
            gate="E05",
            title="Prepare external evidence intake",
            objective="Ensure fake/empty evidence fails and real artifacts have required schemas.",
            operator_actions=["Collect real third-party evidence for E01-E06 external evidence gates", "Attach raw logs/signatures/URLs"],
            evidence_artifacts=["external_evidence_intake_template.json", "third-party benchmark results", "leaderboard URLs", "lab reproduction docs"],
            verification_commands=["python -m acadiar public-gaps"],
            acceptance_criteria=["empty/fake evidence does not pass", "real evidence fills all required fields", "fully_ready_claim_allowed only true with real evidence"],
            cannot_be_automated_by_acadiar=["Create third-party benchmark result", "create official leaderboard record", "forge lab reproduction"],
        )

    def _task_e06(self) -> EvolutionTask:
        return EvolutionTask(
            gate="E06",
            title="Run public usage gap audit",
            objective="Confirm internal gaps are closed and hard external blockers are visible.",
            operator_actions=["Run public gap audit", "Review hard blockers", "Attach SaaS artifact manifest if available"],
            evidence_artifacts=["public gap audit JSON", "SaaS manifest", "hard blocker list"],
            verification_commands=["python -m acadiar public-gaps", "python -m acadiar mini-lab go-no-go"],
            acceptance_criteria=["internal_gaps_closed equals internal_gaps_total", "production_claim_allowed false until E07-E11 close"],
            cannot_be_automated_by_acadiar=["External signoffs", "customer telemetry", "live provider credentials"],
        )

    def _task_e07(self) -> EvolutionTask:
        return EvolutionTask(
            gate="E07",
            title="Collect provider credentials and live model-call evidence",
            objective="Verify ACADIAR can make authorized live provider calls from a secure environment.",
            operator_actions=[
                "Provision provider credentials in deployment secrets manager, not chat.",
                "Run live-call smoke tests against each enabled provider/model lane.",
                "Export request IDs, timestamps, status codes, latency, error rates, and redacted logs.",
                "Attach provider billing/rate-limit evidence if required.",
            ],
            evidence_artifacts=["redacted_live_call_logs.json", "provider_status_receipt.json", "latency_error_telemetry.csv", "secrets_manager_attestation.txt"],
            verification_commands=["python -m acadiar mini-lab go-no-go --provider --live-calls"],
            acceptance_criteria=["credentials are not stored in repo", "at least one authorized live call succeeds", "logs are redacted", "rate/error telemetry is attached"],
            cannot_be_automated_by_acadiar=["Create provider account", "obtain API keys", "access secrets outside approved environment"],
        )

    def _task_e08(self) -> EvolutionTask:
        return EvolutionTask(
            gate="E08",
            title="Validate production deployment and rollback",
            objective="Prove ACADIAR runs in staging/production with health checks, observability, and rollback drill.",
            operator_actions=[
                "Deploy to staging with production-like configuration.",
                "Run readiness/health checks and smoke tests.",
                "Execute rollback drill and record recovery time.",
                "Promote to production only after review gate passes.",
            ],
            evidence_artifacts=["staging_url.txt", "production_url.txt", "health_readiness_logs.json", "rollback_drill_report.md", "deployment_runbook.md"],
            verification_commands=["python -m acadiar mini-lab go-no-go --deployment"],
            acceptance_criteria=["health checks pass", "rollback drill completed", "deployment logs attached", "no unresolved sev1/sev2 incidents"],
            cannot_be_automated_by_acadiar=["Create infrastructure without operator approval", "promote public production alone"],
        )

    def _task_e09(self) -> EvolutionTask:
        return EvolutionTask(
            gate="E09",
            title="Obtain third-party security review",
            objective="Receive independent security assessment and prove remediation of critical/high findings.",
            operator_actions=[
                "Select independent security reviewer.",
                "Provide scoped artifact/package and threat model.",
                "Receive signed report with findings.",
                "Patch critical/high issues and attach remediation evidence.",
            ],
            evidence_artifacts=["signed_security_report.pdf", "threat_model.md", "findings_remediation_matrix.csv", "post_fix_retest_receipt.json"],
            verification_commands=["python -m acadiar mini-lab go-no-go --security"],
            acceptance_criteria=["signed report attached", "critical/high findings remediated or risk-accepted", "retest receipt attached"],
            cannot_be_automated_by_acadiar=["Act as independent third-party reviewer", "sign its own security review"],
        )

    def _task_e10(self) -> EvolutionTask:
        return EvolutionTask(
            gate="E10",
            title="Complete legal and privacy review",
            objective="Confirm public SaaS/app use has acceptable terms, privacy, data handling, and acceptable-use policy.",
            operator_actions=[
                "Route terms, privacy policy, DPA, AUP, retention/export policy to qualified reviewer.",
                "Resolve data-handling and jurisdiction issues.",
                "Attach signed legal/privacy signoff.",
            ],
            evidence_artifacts=["legal_privacy_signoff.pdf", "terms.md", "privacy_policy.md", "dpa_review.md", "aup.md", "retention_export_policy.md"],
            verification_commands=["python -m acadiar mini-lab go-no-go --legal"],
            acceptance_criteria=["qualified signoff attached", "privacy/data retention policy complete", "AUP covers unsafe capability requests"],
            cannot_be_automated_by_acadiar=["Provide legal advice as counsel", "sign its own legal/privacy approval"],
        )

    def _task_e11(self) -> EvolutionTask:
        return EvolutionTask(
            gate="E11",
            title="Run controlled customer pilot and collect telemetry",
            objective="Prove the product works for real users under monitored, bounded pilot conditions.",
            operator_actions=[
                "Recruit pilot cohort with consent and support channel.",
                "Run pilot under approved scope after E07-E10 are ready.",
                "Collect usage metrics, incidents, support tickets, qualitative feedback, and retention indicators.",
                "Summarize go/no-go recommendation from real telemetry.",
            ],
            evidence_artifacts=["pilot_cohort_register.csv", "usage_telemetry.json", "incident_log.csv", "support_ticket_export.csv", "pilot_feedback_summary.md", "customer_pilot_go_no_go.md"],
            verification_commands=["python -m acadiar mini-lab go-no-go --provider --live-calls --deployment --security --legal --customer-pilot"],
            acceptance_criteria=["pilot telemetry attached", "incidents reviewed", "support outcomes acceptable", "E01-E10 also closed"],
            cannot_be_automated_by_acadiar=["Invent customer usage", "fabricate telemetry", "consent on behalf of customers"],
        )

    def _unknown_task(self, gate: str) -> EvolutionTask:
        return EvolutionTask(
            gate=gate,
            title=f"Define evidence task for {gate}",
            objective="Unknown gate; operator must define proof schema.",
            operator_actions=["Map gate to proof requirement", "Define artifacts", "Add regression test"],
            evidence_artifacts=["gate_definition.md", "proof_schema.json"],
            verification_commands=["python -m acadiar mini-lab go-no-go"],
            acceptance_criteria=["gate definition exists", "proof requirement cannot be faked"],
            cannot_be_automated_by_acadiar=["Guess external proof semantics"],
        )


def generate_evolution_path_for_status(status_file: str | Path | None = None) -> dict[str, Any]:
    status_file = Path(status_file) if status_file else ARTIFACTS / "mini_lab_status.json"
    return SupernovaEvolutionaryEngine().generate_from_status(status_file).to_dict()
