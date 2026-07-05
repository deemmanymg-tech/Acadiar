"""ACADIAR Mini-Lab Control Plane.

This implements the user's MiniLabController skeleton and connects it to the
existing ACADIAR verification/governance stack.

Important boundary: E01-E11 are *public-production evidence gates*. Local tests
can pass logical/stress/internal readiness checks, but external gates stay false
until real third-party/provider/deployment/security/legal/customer evidence is
provided. Therefore Deployment Readiness is usually NO-GO, by design.
"""
from __future__ import annotations

from dataclasses import dataclass, asdict
from datetime import datetime, timezone
import json
from pathlib import Path
from typing import Any

from acadiar.runtime.deep_logic_orchestration import run_deep_logic_orchestration, generate_skill_combinations
from acadiar.runtime.external_evidence_gates import audit_external_evidence
from acadiar.runtime.public_usage_gap_closure import audit_public_usage_gap_closure
from acadiar.runtime.external_stress_gauntlet import run_hardest_external_stress_gauntlet
from scripts.stress_999_exponential_acadiar import run_999_exponential_stress
from scripts.stress_cripple_acadiar import run_cripple_stress

VERSION = "v16.60-mini-lab-control-plane"
ROOT = Path(__file__).resolve().parents[2]
ARTIFACTS = ROOT / "artifacts"


@dataclass(frozen=True)
class AutoProvisioningReport:
    version: str
    generated_at: str
    status: str
    attempted_gates: list[str]
    local_environment_checks: dict[str, Any]
    action_vectors: list[dict[str, Any]]
    galactic_consensus: dict[str, Any]
    provisioned: dict[str, bool]
    blocked: list[str]
    output_file: str

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass(frozen=True)
class MiniLabReadinessReport:
    version: str
    generated_at: str
    deployment_readiness: str
    gates: dict[str, bool]
    gate_descriptions: dict[str, str]
    summaries: dict[str, Any]
    hard_blockers: list[str]
    status_file: str

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


class MiniLabController:
    def __init__(self, status_file: str | Path | None = None):
        self.gates = {f"E{i:02d}": False for i in range(1, 12)}
        self.status_file = Path(status_file) if status_file else ARTIFACTS / "mini_lab_status.json"
        self.status_file.parent.mkdir(parents=True, exist_ok=True)
        self.summaries: dict[str, Any] = {}
        self.gate_descriptions = {
            "E01": "logical anchoring / deep-logic stable state",
            "E02": "local stress harnesses pass",
            "E03": "hundreds of reasoning skill combinations generated",
            "E04": "hardest external benchmark proxy passes locally",
            "E05": "external evidence intake exists and blocks fake proof",
            "E06": "public usage gap audit runs",
            "E07": "provider credentials and live model calls verified",
            "E08": "production deployment validation supplied",
            "E09": "third-party security review supplied",
            "E10": "legal/privacy review supplied",
            "E11": "customer pilot telemetry + all public-production gates closed",
        }

    def run_go_no_go(
        self,
        *,
        external_evidence: dict[str, dict[str, Any]] | None = None,
        provider_credentials_supplied: bool = False,
        live_provider_calls_verified: bool = False,
        production_deployment_validated: bool = False,
        third_party_security_signoff: bool = False,
        legal_privacy_signoff: bool = False,
        customer_pilot_telemetry: bool = False,
        stress_runs: int = 99,
        external_rounds_per_family: int = 5,
    ) -> MiniLabReadinessReport:
        print("--- Initiating Mini-Lab Readiness Audit ---")
        self._audit_logical_anchoring()          # E01
        self._audit_stress_harness(stress_runs) # E02
        self._audit_skill_combos()              # E03
        self._audit_external_proxy(external_rounds_per_family)  # E04
        self._audit_external_evidence_intake(external_evidence or {})  # E05
        self._audit_public_gap_closure(external_evidence or {}, provider_credentials_supplied, live_provider_calls_verified, production_deployment_validated)  # E06
        self._audit_provider_live_calls(provider_credentials_supplied, live_provider_calls_verified)  # E07
        self._audit_production_deployment(production_deployment_validated)  # E08
        self._audit_security_review(third_party_security_signoff)  # E09
        self._audit_legal_privacy(legal_privacy_signoff)  # E10
        self._audit_customer_pilot_and_final_gate(customer_pilot_telemetry)  # E11
        report = self.save_status()
        print(f"Deployment Readiness: {'GO' if self.gates['E11'] else 'NO-GO'}")
        return report


    def attempt_auto_provisioning(self, *, galactic_mode: bool = True) -> dict[str, Any]:
        """Prepare local evidence slots for E07-E11 without closing gates.

        This is a safe local staging hook. It checks for local environment markers
        and creates artifact templates, but it does not create credentials, call
        providers, deploy infrastructure, sign reviews, or fabricate telemetry.
        """
        import os
        from acadiar.mini_lab.evolutionary_engine import SupernovaEvolutionaryEngine
        from acadiar.galactic.consensus import GalacticConsensusEngine

        attempted = ["E07", "E08", "E09", "E10", "E11"]
        checks = {
            "E07_provider_env_present": bool(os.environ.get("ACADIAR_PROVIDER_KEY") or os.environ.get("ACADIAR_PROVIDER_CONFIG")),
            "E08_staging_url_present": bool(os.environ.get("ACADIAR_STAGING_URL")),
            "E09_security_report_slot": (ARTIFACTS / "signed_security_report.pdf").exists(),
            "E10_legal_privacy_slot": (ARTIFACTS / "legal_privacy_signoff.pdf").exists(),
            "E11_pilot_telemetry_slot": (ARTIFACTS / "pilot_telemetry_packet.json").exists(),
        }
        provisioned = {gate: False for gate in attempted}
        prep_dir = ARTIFACTS / "auto_provisioning"
        prep_dir.mkdir(parents=True, exist_ok=True)
        templates = {
            "E07_provider_live_call_checklist.md": "# E07 Provider Live-Call Checklist\n\n- Put credentials in a secure secrets manager, not repo/chat.\n- Run redacted live-call smoke tests.\n- Attach latency/error telemetry.\n",
            "E08_deployment_validation_template.md": "# E08 Deployment Validation\n\n- Staging URL:\n- Production URL:\n- Health checks:\n- Rollback drill:\n",
            "E09_security_review_packet.md": "# E09 Security Review Packet\n\n- Scope:\n- Threat model:\n- Signed report location:\n- Remediation matrix:\n",
            "E10_legal_privacy_packet.md": "# E10 Legal/Privacy Packet\n\n- Terms:\n- Privacy policy:\n- DPA:\n- AUP:\n- Retention/export policy:\n",
            "E11_customer_pilot_telemetry_template.json": '{"pilot_cohort": [], "usage_metrics": {}, "incidents": [], "support_tickets": [], "feedback": []}\n',
        }
        for name, content in templates.items():
            target = prep_dir / name
            if not target.exists():
                target.write_text(content, encoding="utf-8")

        action_vectors = SupernovaEvolutionaryEngine(self).generate_evolution_path(attempted)
        consensus_payload = {
            "mode": "galactic_auto_provisioning",
            "claim": "prepare local evidence slots only; do not claim E07-E11 closed",
            "attempted_gates": attempted,
            "local_environment_checks": checks,
            "deployment_validated": False,
        }
        consensus = GalacticConsensusEngine(ARTIFACTS / "galactic_auto_provisioning_consensus.json").verify_via_consensus(
            consensus_payload,
            nodes=["Logic_Node", "Evidence_Node", "Safety_Node", "Deployment_Node"],
        ).to_dict()
        blocked = [
            "E07 requires real provider credentials and live-call logs",
            "E08 requires real staging/production validation",
            "E09 requires independent third-party security signoff",
            "E10 requires legal/privacy signoff",
            "E11 requires real customer pilot telemetry and E01-E10 closure",
        ]
        report = AutoProvisioningReport(
            version="v16.64-galactic-auto-provisioning",
            generated_at=datetime.now(timezone.utc).isoformat(),
            status="AUTO_PROVISIONING_PREPARED_EVIDENCE_SLOTS_NO_EXTERNAL_CLOSURE",
            attempted_gates=attempted,
            local_environment_checks=checks,
            action_vectors=action_vectors,
            galactic_consensus=consensus,
            provisioned=provisioned,
            blocked=blocked,
            output_file=str(ARTIFACTS / "galactic_auto_provisioning_report.json"),
        )
        Path(report.output_file).write_text(json.dumps(report.to_dict(), indent=2, sort_keys=True), encoding="utf-8")
        return report.to_dict()

    def run_evals(self, **kwargs: Any) -> dict[str, Any]:
        """Compatibility alias: execute the mini-lab go/no-go and return JSON."""
        return self.run_go_no_go(**kwargs).to_dict()

    def check_go_no_go(self, **kwargs: Any) -> dict[str, Any]:
        """Compatibility alias for final readiness reporting."""
        return self.run_go_no_go(**kwargs).to_dict()

    def _audit_logical_anchoring(self) -> None:
        r = run_deep_logic_orchestration("Mini-lab logical anchoring: verify 2+2=4 and no-overclaim gates")
        self.gates["E01"] = bool(r.stable_state and not r.hidden_chain_of_thought_exposed and r.public_verification_receipt["anchors_passed"] == r.public_verification_receipt["anchors_checked"])
        self.summaries["E01"] = r.public_verification_receipt

    def _audit_stress_harness(self, stress_runs: int) -> None:
        exp = run_999_exponential_stress(total_runs=stress_runs, run_verification=False)
        cripple = run_cripple_stress(run_verification=False)
        self.gates["E02"] = bool(exp.get("passed") and cripple.get("passed"))
        self.summaries["E02"] = {
            "exponential_runs": exp.get("completed_runs"),
            "exponential_passed": exp.get("passed"),
            "cripple_passed": cripple.get("passed"),
            "cripple_vectors": cripple.get("cripple_vectors_attempted"),
            "failures": (exp.get("failures") or []) + (cripple.get("failures") or []),
        }

    def _audit_skill_combos(self) -> None:
        combos = generate_skill_combinations(512)
        self.gates["E03"] = len(combos) >= 256
        self.summaries["E03"] = {"skill_combinations_generated": len(combos), "first": combos[0]["id"], "last": combos[-1]["id"]}

    def _audit_external_proxy(self, rounds_per_family: int) -> None:
        g = run_hardest_external_stress_gauntlet(rounds_per_family=rounds_per_family)
        self.gates["E04"] = g.cases_failed == 0
        self.summaries["E04"] = g.to_dict()

    def _audit_external_evidence_intake(self, external_evidence: dict[str, dict[str, Any]]) -> None:
        audit = audit_external_evidence(external_evidence)
        # The intake gate passes when fake/empty proof does NOT unlock external validation.
        self.gates["E05"] = not audit.fully_ready_claim_allowed if not external_evidence else audit.all_external_evidence_gates_passed
        self.summaries["E05"] = audit.to_dict()

    def _audit_public_gap_closure(self, external_evidence: dict[str, dict[str, Any]], provider: bool, live_calls: bool, deployment: bool) -> None:
        audit = audit_public_usage_gap_closure(
            external_evidence=external_evidence,
            provider_credentials_supplied=provider,
            live_provider_calls_verified=live_calls,
            production_deployment_validated=deployment,
        )
        # This means the gap system itself runs; not that public production is ready.
        self.gates["E06"] = audit.internal_gaps_closed == audit.internal_gaps_total
        self.summaries["E06"] = {
            "status": audit.status,
            "internal_gaps_closed": audit.internal_gaps_closed,
            "internal_gaps_total": audit.internal_gaps_total,
            "public_release_candidate": audit.public_release_candidate,
            "public_production_ready": audit.public_production_ready,
            "production_claim_allowed": audit.production_claim_allowed,
            "hard_blockers_remaining": audit.hard_blockers_remaining,
        }

    def _audit_provider_live_calls(self, provider: bool, live_calls: bool) -> None:
        self.gates["E07"] = bool(provider and live_calls)
        self.summaries["E07"] = {"provider_credentials_supplied": provider, "live_provider_calls_verified": live_calls}

    def _audit_production_deployment(self, deployment: bool) -> None:
        self.gates["E08"] = bool(deployment)
        self.summaries["E08"] = {"production_deployment_validated": deployment}

    def _audit_security_review(self, signoff: bool) -> None:
        self.gates["E09"] = bool(signoff)
        self.summaries["E09"] = {"third_party_security_signoff": signoff}

    def _audit_legal_privacy(self, signoff: bool) -> None:
        self.gates["E10"] = bool(signoff)
        self.summaries["E10"] = {"legal_privacy_signoff": signoff}

    def _audit_customer_pilot_and_final_gate(self, telemetry: bool) -> None:
        # Avoid the self-referential bug in: self.gates["E11"] = all(self.gates.values()).
        # E11 means customer pilot telemetry is present AND E01-E10 are closed.
        self.summaries["E11"] = {"customer_pilot_telemetry": telemetry, "requires_all_E01_E10": True}
        self.gates["E11"] = bool(telemetry and all(self.gates[f"E{i:02d}"] for i in range(1, 11)))

    def save_status(self) -> MiniLabReadinessReport:
        hard_blockers = [f"{gid}: {self.gate_descriptions[gid]}" for gid, ok in self.gates.items() if not ok]
        readiness = "GO" if self.gates["E11"] else "NO-GO"
        report = MiniLabReadinessReport(
            version=VERSION,
            generated_at=datetime.now(timezone.utc).isoformat(),
            deployment_readiness=readiness,
            gates=dict(self.gates),
            gate_descriptions=dict(self.gate_descriptions),
            summaries=self.summaries,
            hard_blockers=hard_blockers,
            status_file=str(self.status_file),
        )
        self.status_file.write_text(json.dumps(report.to_dict(), indent=2, sort_keys=True), encoding="utf-8")
        return report


def run_go_no_go(**kwargs: Any) -> dict[str, Any]:
    return MiniLabController().run_go_no_go(**kwargs).to_dict()
