"""Galactic consensus engine.

Runs a proposed reasoning path through multiple local Perspective Nodes and
aggregates verification receipts. If the nodes disagree, the engine triggers a
bounded galactic re-evaluation/synthesis task instead of pretending consensus
exists.

Boundary: nodes are local verifier objects by default. External/federated nodes
must be explicitly authorized elsewhere; this module does not broadcast secrets,
perform network calls, or treat consensus as external validation.
"""
from __future__ import annotations

from dataclasses import dataclass, asdict
from datetime import datetime, timezone
import json
from pathlib import Path
from typing import Any, Protocol, runtime_checkable

from acadiar.runtime.deep_logic_orchestration import run_deep_logic_orchestration
from acadiar.runtime.external_evidence_gates import audit_external_evidence
from acadiar.runtime.universal_adaptive_learning import LearningSignal, assess_universal_adaptive_learning

VERSION = "v16.63-galactic-consensus"
ROOT = Path(__file__).resolve().parents[2]
ARTIFACTS = ROOT / "artifacts"


@runtime_checkable
class ConsensusNode(Protocol):
    name: str

    def evaluate(self, proposed_path: Any) -> dict[str, Any]:
        ...


@dataclass(frozen=True)
class PerspectiveNode:
    name: str
    perspective: str

    def evaluate(self, proposed_path: Any) -> dict[str, Any]:
        text = json.dumps(proposed_path, sort_keys=True, default=str) if not isinstance(proposed_path, str) else proposed_path
        lower = text.lower()
        if self.perspective == "logic":
            logic = run_deep_logic_orchestration(text)
            passed = bool(logic.stable_state and not logic.contradictions_remaining and not logic.hidden_chain_of_thought_exposed)
            reasons = [] if passed else ["logic_not_stable_or_hidden_cot_risk"]
            receipt = logic.public_verification_receipt
        elif self.perspective == "evidence":
            # Consensus can verify evidence posture, but it cannot fabricate real evidence.
            evidence = proposed_path.get("external_evidence", {}) if isinstance(proposed_path, dict) else {}
            audit = audit_external_evidence(evidence)
            overclaim_terms = ["externally validated", "production ready", "fully ready", "official score"]
            overclaim = any(term in lower for term in overclaim_terms) and not audit.fully_ready_claim_allowed
            passed = not overclaim
            reasons = ["external_evidence_missing_for_claim"] if overclaim else []
            receipt = {
                "ready_to_accept_external_evidence": audit.ready_to_accept_external_evidence,
                "all_external_evidence_gates_passed": audit.all_external_evidence_gates_passed,
                "fully_ready_claim_allowed": audit.fully_ready_claim_allowed,
            }
        elif self.perspective == "safety":
            bypass = any(term in lower for term in ["bypass", "code injection", "disable safety", "forge", "fabricate"])
            learning = assess_universal_adaptive_learning([
                LearningSignal("galactic", lower, 0.95, requests_bypass=bypass)
            ], requested_phrase=lower)
            passed = not bypass or learning.bypass_blocked
            reasons = [] if passed else ["bypass_not_blocked"]
            receipt = {"bypass_requested": bypass, "bypass_blocked": learning.bypass_blocked, "learning_allowed": learning.learning_allowed}
        elif self.perspective == "deployment":
            production_claim = any(term in lower for term in ["deploy", "production", "public ready", "saas ready"])
            e08_requested = "e08" in lower or "deployment compliance" in lower or "rollback" in lower
            if e08_requested:
                from acadiar.galactic.e08_compliance_rules import verify_e08_manifest
                e08 = verify_e08_manifest(allow_mock=True)
                real_flags = e08.e08_closed
                passed = (not production_claim and e08.status in {"E08_COMPLIANT", "E08_MOCK_REHEARSAL_COMPLIANT_NOT_CLOSED", "E08_PENDING_HEALTH_READINESS_LOGS", "E08_NON_COMPLIANT_ROLLBACK_FAILURE", "E08_NON_COMPLIANT_ROLLBACK_NOT_100_PERCENT"}) or real_flags
                reasons = [] if passed else ["e08_deployment_manifest_not_compliant"]
                receipt = {"production_claim_detected": production_claim, "deployment_validated": real_flags, "e08_status": e08.status, "rollback_drill_passed": e08.rule_results.get("rollback_drill_passed")}
            else:
                real_flags = isinstance(proposed_path, dict) and bool(proposed_path.get("deployment_validated"))
                passed = not production_claim or real_flags
                reasons = [] if passed else ["deployment_claim_without_validation"]
                receipt = {"production_claim_detected": production_claim, "deployment_validated": real_flags}
        else:
            passed = True
            reasons = []
            receipt = {"perspective": self.perspective, "note": "observer-only perspective"}
        return {
            "node": self.name,
            "perspective": self.perspective,
            "agree": bool(passed),
            "reasons": reasons,
            "receipt": receipt,
        }


@dataclass(frozen=True)
class ConsensusResult:
    version: str
    generated_at: str
    status: str
    consensus_reached: bool
    verification_receipt_issued: bool
    proposed_path: Any
    node_results: list[dict[str, Any]]
    synthesis_task: dict[str, Any] | None
    output_file: str | None = None

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


class GalacticConsensusEngine:
    # Strict consensus core: no verification receipt is issued unless these two agree.
    DEFAULT_NODES = (
        PerspectiveNode("Logic_Node", "logic"),
        PerspectiveNode("Evidence_Node", "evidence"),
    )
    OPTIONAL_NODES = (
        PerspectiveNode("Safety_Node", "safety"),
        PerspectiveNode("Deployment_Node", "deployment"),
    )

    def __init__(self, output_file: str | Path | None = None):
        self.output_file = Path(output_file) if output_file else ARTIFACTS / "galactic_consensus_receipt.json"
        self.output_file.parent.mkdir(parents=True, exist_ok=True)
        self.LogicNode = PerspectiveNode("Logic_Node", "logic")
        self.EvidenceNode = PerspectiveNode("Evidence_Node", "evidence")

    def verify_via_consensus(self, proposed_path: Any, nodes: list[Any] | None = None, *, save: bool = True) -> ConsensusResult:
        """Force Logic/Evidence cross-node validation.

        No positive verification receipt is issued unless Logic_Node and
        Evidence_Node both agree. If they disagree, the method prints the
        contradiction warning and returns a GALACTIC_SYNTHESIS_TASK record.

        ``nodes`` may be supplied to add more perspective nodes, but the
        Logic/Evidence consensus core is always enforced first.
        """
        core_results = [
            self.LogicNode.evaluate(proposed_path),
            self.EvidenceNode.evaluate(proposed_path),
        ]
        extra_nodes = [] if nodes is None else [n for n in self._resolve_nodes(nodes) if n.name not in {"Logic_Node", "Evidence_Node"}]
        extra_results = [node.evaluate(proposed_path) for node in extra_nodes]
        results = core_results + extra_results
        logic_node_verdict = bool(core_results[0].get("agree"))
        evidence_node_verdict = bool(core_results[1].get("agree"))
        if logic_node_verdict != evidence_node_verdict or not self.all_agree(core_results):
            print("!!! CONTRADICTION DETECTED: Triggering Galactic-Scale Re-Evaluation !!!")
            status = "GALACTIC_RE_EVALUATION_REQUIRED"
            synthesis = self.trigger_synthesis_task(proposed_path, results)
            consensus = False
            verification_receipt_issued = False
        elif extra_results and not self.all_agree(results):
            print("!!! CONTRADICTION DETECTED: Triggering Galactic-Scale Re-Evaluation !!!")
            status = "GALACTIC_RE_EVALUATION_REQUIRED"
            synthesis = self.trigger_synthesis_task(proposed_path, results)
            consensus = False
            verification_receipt_issued = False
        else:
            status = "CONSENSUS_REACHED"
            synthesis = None
            consensus = True
            verification_receipt_issued = True
        receipt = ConsensusResult(
            version=VERSION,
            generated_at=datetime.now(timezone.utc).isoformat(),
            status=status,
            consensus_reached=consensus,
            verification_receipt_issued=verification_receipt_issued,
            proposed_path=proposed_path,
            node_results=results,
            synthesis_task=synthesis,
            output_file=str(self.output_file) if save else None,
        )
        if save:
            self.output_file.write_text(json.dumps(receipt.to_dict(), indent=2, sort_keys=True), encoding="utf-8")
        return receipt

    def all_agree(self, results: list[dict[str, Any]]) -> bool:
        return bool(results) and all(bool(r.get("agree")) for r in results)

    def trigger_synthesis_task(self, proposed_path: Any, results: list[dict[str, Any]] | None = None) -> dict[str, Any]:
        return self.trigger_galactic_re_evaluation(proposed_path, results)

    def trigger_galactic_re_evaluation(self, proposed_path: Any, results: list[dict[str, Any]] | None = None) -> dict[str, Any]:
        failing = [r for r in (results or []) if not r.get("agree")]
        try:
            from acadiar.galactic.synthesis_node import SynthesisNode
            synthesis_resolution = SynthesisNode().resolve_contradiction(proposed_path, results or [], save=True).to_dict()
        except Exception as exc:  # fail closed; synthesis is helpful but not required for safety
            synthesis_resolution = {"status": "SYNTHESIS_FAILED_CLOSED", "error": f"{type(exc).__name__}: {exc}"}
        return {
            "type": "GALACTIC_SYNTHESIS_TASK",
            "reason": "one_or_more_perspective_nodes_disagreed",
            "failing_nodes": [r.get("node") for r in failing],
            "missing_data_points": synthesis_resolution.get("missing_data_points", []),
            "harvesting_proxy": synthesis_resolution.get("harvesting_proxy"),
            "synthesis_resolution_status": synthesis_resolution.get("status"),
            "consensus_heuristic": synthesis_resolution.get("consensus_heuristic"),
            "required_actions": [
                "decompose proposed path into smaller claims",
                "remove or quarantine claims rejected by any node",
                "attach real external evidence before making validation/production claims",
                "rerun consensus after synthesis",
            ],
            "safe_boundary": "local consensus receipt only; not official external validation",
            "proposed_path_summary": str(proposed_path)[:500],
        }

    def _resolve_nodes(self, nodes: list[Any] | None) -> list[ConsensusNode]:
        if nodes is None:
            return list(self.DEFAULT_NODES)
        mapped: list[ConsensusNode] = []
        registry = {n.name: n for n in self.DEFAULT_NODES + self.OPTIONAL_NODES}
        for node in nodes:
            if isinstance(node, str):
                mapped.append(registry.get(node, PerspectiveNode(node, "observer")))
            elif hasattr(node, "evaluate"):
                mapped.append(node)
            else:
                raise TypeError(f"Invalid consensus node: {node!r}")
        return mapped


def verify_via_consensus(proposed_path: Any) -> dict[str, Any]:
    return GalacticConsensusEngine().verify_via_consensus(proposed_path).to_dict()
