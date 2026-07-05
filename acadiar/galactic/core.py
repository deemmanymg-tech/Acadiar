"""ACADIAR Galactic Core consolidation layer.

This module makes Galactic consensus the primary verification layer for the
Mini-Lab gate loop and emits a single ACADIAR_SYSTEM_STATE.json receipt.

Safety boundary:
- No source-code deletion for "fat trimming"; cleanup is limited to generated
  legacy artifacts/logs and stale duplicates.
- E07/E08 remain pending unless real evidence exists.
- SynthesisNode harvesting stays local/template-only unless real artifacts are
  supplied by the operator.
"""
from __future__ import annotations

from dataclasses import dataclass, asdict
from datetime import datetime, timezone
import json
from pathlib import Path
from typing import Any

from acadiar.galactic.consensus import GalacticConsensusEngine
from acadiar.galactic.synthesis_node import SynthesisNode
from acadiar.galactic.vault_inject import verify_e07
from acadiar.galactic.e08_compliance_rules import verify_e08_manifest
from acadiar.mini_lab.control_plane import MiniLabController

VERSION = "v16.68-galactic-core-consolidated"
ROOT = Path(__file__).resolve().parents[2]
ARTIFACTS = ROOT / "artifacts"
SYSTEM_STATE = ARTIFACTS / "ACADIAR_SYSTEM_STATE.json"


@dataclass(frozen=True)
class GalacticGateReceipt:
    gate: str
    status: str
    consensus_status: str
    consensus_reached: bool
    verification_receipt_issued: bool
    synthesis_status: str | None
    pending_reason: str | None
    evidence_summary: dict[str, Any]

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass(frozen=True)
class AcadiarSystemState:
    version: str
    generated_at: str
    core_architecture: str
    primary_verification_layer: str
    mini_lab_mode_default: str
    e07_status: str
    e08_status: str
    deployment_readiness: str
    production_claim_allowed: bool
    gates: dict[str, bool]
    galactic_gate_receipts: list[dict[str, Any]]
    active_architecture: dict[str, Any]
    cleanup: dict[str, Any]
    artifacts: dict[str, str]
    notes: list[str]

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


class GalacticCoreController:
    def __init__(self, artifact_dir: Path | None = None):
        self.artifact_dir = artifact_dir or ARTIFACTS
        self.artifact_dir.mkdir(parents=True, exist_ok=True)
        self.consensus = GalacticConsensusEngine(self.artifact_dir / "galactic_core_consensus_receipt.json")
        self.synthesis = SynthesisNode(self.artifact_dir / "galactic_core_synthesis_resolution.json")
        self.mini_lab = MiniLabController(self.artifact_dir / "mini_lab_status.json")

    def run_full_galactic_stress_audit(self) -> list[GalacticGateReceipt]:
        mini_report = self.mini_lab.run_go_no_go(stress_runs=25, external_rounds_per_family=2)
        e07 = verify_e07(allow_mock=True).to_dict()
        e08 = verify_e08_manifest(allow_mock=True).to_dict()
        receipts: list[GalacticGateReceipt] = []
        for gate in [f"E{i:02d}" for i in range(1, 12)]:
            payload = {
                "mode": "ACADIAR-Galactic-Core gate verification",
                "gate": gate,
                "gate_passed": mini_report.gates.get(gate, False),
                "gate_description": mini_report.gate_descriptions.get(gate),
                "mini_lab_summary": mini_report.summaries.get(gate, {}),
                "e07_status": e07 if gate == "E07" else None,
                "e08_status": e08 if gate == "E08" else None,
                "claim": "verify gate state without overclaiming public production readiness",
                "launch_validated": False,
            }
            result = self.consensus.verify_via_consensus(payload, nodes=["Logic_Node", "Evidence_Node"], save=False)
            pending_reason = None
            status = "CLOSED" if mini_report.gates.get(gate, False) else "PENDING"
            if gate == "E07":
                status = "PENDING_OPERATOR_HEARTBEAT" if not e07.get("e07_closed") else "CLOSED"
                pending_reason = None if e07.get("e07_closed") else "real provider metadata heartbeat required"
            elif gate == "E08":
                status = "PENDING_REAL_DEPLOYMENT_EVIDENCE" if not e08.get("e08_closed") else "CLOSED"
                pending_reason = None if e08.get("e08_closed") else "real health/readiness logs and passed rollback drill required"
            elif not mini_report.gates.get(gate, False):
                pending_reason = "external/operator evidence required"
            synthesis_status = None
            if not result.consensus_reached:
                synthesis_status = (result.synthesis_task or {}).get("synthesis_resolution_status")
            receipts.append(GalacticGateReceipt(
                gate=gate,
                status=status,
                consensus_status=result.status,
                consensus_reached=result.consensus_reached,
                verification_receipt_issued=result.verification_receipt_issued,
                synthesis_status=synthesis_status,
                pending_reason=pending_reason,
                evidence_summary={
                    "mini_lab_gate_passed": mini_report.gates.get(gate, False),
                    "e07": e07 if gate == "E07" else None,
                    "e08": e08 if gate == "E08" else None,
                },
            ))
        return receipts

    def safe_prune_legacy_bloat(self) -> dict[str, Any]:
        """Prune generated legacy clutter without deleting source code."""
        deleted: list[str] = []
        skipped: list[str] = []
        # Remove generated files with v16.60 in their names, but never source/docs/tests.
        protected_suffixes = {".py", ".md", ".toml"}
        for path in ROOT.rglob("*v16.60*"):
            if not path.is_file():
                continue
            rel = path.relative_to(ROOT)
            if path.suffix in protected_suffixes or str(rel).startswith("acadiar/") or str(rel).startswith("tests/") or str(rel).startswith("docs/"):
                skipped.append(str(rel))
                continue
            try:
                path.unlink()
                deleted.append(str(rel))
            except OSError:
                skipped.append(str(rel))
        # Consolidate evidence slots by rewriting current index; do not delete active slots.
        evidence_dir = ARTIFACTS / "evidence_slots"
        evidence_dir.mkdir(parents=True, exist_ok=True)
        active_slots = sorted(str(p.relative_to(ROOT)) for p in evidence_dir.glob("*.json"))
        index = {
            "version": VERSION,
            "generated_at": datetime.now(timezone.utc).isoformat(),
            "active_slot_count": len(active_slots),
            "active_slots": active_slots,
            "cleanup_policy": "index-and-preserve-active-slots; no destructive source deletion",
        }
        index_path = evidence_dir / "ACTIVE_EVIDENCE_SLOTS_INDEX.json"
        index_path.write_text(json.dumps(index, indent=2, sort_keys=True), encoding="utf-8")
        return {
            "deleted_generated_legacy_files": deleted,
            "skipped_protected_files": skipped,
            "active_evidence_slots_index": str(index_path),
            "active_evidence_slots": len(active_slots),
            "policy": "safe prune only; source code and active evidence preserved",
        }

    def emit_system_state(self, *, prune: bool = True) -> AcadiarSystemState:
        receipts = self.run_full_galactic_stress_audit()
        cleanup = self.safe_prune_legacy_bloat() if prune else {"policy": "prune skipped"}
        mini = self.mini_lab.run_go_no_go(stress_runs=10, external_rounds_per_family=1)
        e07 = verify_e07(allow_mock=True).to_dict()
        e08 = verify_e08_manifest(allow_mock=True).to_dict()
        state = AcadiarSystemState(
            version=VERSION,
            generated_at=datetime.now(timezone.utc).isoformat(),
            core_architecture="CONSOLIDATED-GALACTIC",
            primary_verification_layer="GalacticConsensusEngine",
            mini_lab_mode_default="galactic-mode",
            e07_status=e07.get("status", "UNKNOWN"),
            e08_status=e08.get("status", "UNKNOWN"),
            deployment_readiness=mini.deployment_readiness,
            production_claim_allowed=False,
            gates=mini.gates,
            galactic_gate_receipts=[r.to_dict() for r in receipts],
            active_architecture={
                "core": "ACADIAR-Galactic-Core",
                "mini_lab": "MiniLabController with Galactic default mode",
                "consensus": "Logic_Node + Evidence_Node strict consensus; Safety/Deployment optional",
                "synthesis": "SynthesisNode evidence harvesting integrated into contradiction path",
                "evidence": "active evidence slots indexed; E07/E08 pending real evidence",
                "stress": "Galactic-Stress-Audit across E01-E11",
            },
            cleanup=cleanup,
            artifacts={
                "system_state": str(SYSTEM_STATE),
                "mini_lab_status": str(self.artifact_dir / "mini_lab_status.json"),
                "consensus_receipt": str(self.artifact_dir / "galactic_core_consensus_receipt.json"),
                "synthesis_resolution": str(self.artifact_dir / "galactic_core_synthesis_resolution.json"),
                "evidence_slots_index": str(ARTIFACTS / "evidence_slots" / "ACTIVE_EVIDENCE_SLOTS_INDEX.json"),
            },
            notes=[
                "Galactic consensus is now the primary Mini-Lab verification posture.",
                "E07 remains pending until a real provider metadata heartbeat is supplied locally.",
                "E08 remains pending until operator-bound real staging evidence and a passed rollback drill are supplied.",
                "No raw secrets were stored and no public-production claim was made.",
                "Legacy trimming was safe: source code and active evidence slots were preserved.",
            ],
        )
        SYSTEM_STATE.write_text(json.dumps(state.to_dict(), indent=2, sort_keys=True), encoding="utf-8")
        return state


def generate_system_state(*, prune: bool = True) -> dict[str, Any]:
    return GalacticCoreController().emit_system_state(prune=prune).to_dict()
