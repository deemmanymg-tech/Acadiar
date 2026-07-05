"""Galactic Synthesis Node.

Autonomous synthesis for Logic/Evidence contradictions.

When consensus fails, this node:
1. identifies the missing data points required by Evidence_Node;
2. maps them to authorized local harvesting proxies/evidence slots;
3. refines the logical path into a no-overclaim version;
4. triggers bounded re-verification;
5. stores a Consensus_Heuristic when the revised path reaches consensus.

Boundary: the Harvesting Proxy only gathers local metadata/templates and required
field names. It does not fetch secrets, call providers, scrape private systems,
fabricate evidence, or close E07-E11 without real artifacts.
"""
from __future__ import annotations

from dataclasses import dataclass, asdict
from datetime import datetime, timezone
import json
from pathlib import Path
from typing import Any

from acadiar.runtime.external_evidence_gates import REQUIRED_SCHEMAS

VERSION = "v16.65-galactic-synthesis-node"
ROOT = Path(__file__).resolve().parents[2]
ARTIFACTS = ROOT / "artifacts"

E07_E11_REQUIREMENTS: dict[str, list[str]] = {
    "E07": ["provider credentials in secure secrets manager", "redacted live-call logs", "latency/error telemetry", "provider request IDs"],
    "E08": ["staging URL", "production URL", "health/readiness logs", "rollback drill report"],
    "E09": ["signed third-party security report", "findings list", "remediation evidence", "retest receipt"],
    "E10": ["legal/privacy signoff", "terms review", "privacy policy review", "DPA/AUP/retention review"],
    "E11": ["pilot cohort", "usage telemetry", "incident log", "support ticket export", "customer feedback summary"],
}


@dataclass(frozen=True)
class HarvestingProxyResult:
    proxy_name: str
    authorized_scope: str
    missing_data_points: list[str]
    local_artifact_slots: list[str]
    fetched_real_external_data: bool
    notes: list[str]

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass(frozen=True)
class ConsensusHeuristic:
    id: str
    contradiction_signature: str
    resolution_rule: str
    evidence_requirements: list[str]
    stored_at: str
    status: str = "active_regression_hint"

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass(frozen=True)
class SynthesisResolution:
    version: str
    generated_at: str
    status: str
    logical_path: Any
    contradiction_detected: bool
    missing_data_points: list[str]
    harvesting_proxy: dict[str, Any]
    refined_logical_path: dict[str, Any]
    reverification: dict[str, Any]
    consensus_heuristic: dict[str, Any] | None
    output_file: str | None = None

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


class SynthesisNode:
    """
    Autonomous evidence-harvesting module.

    It extracts missing evidence requirements and maps them to authorized local
    proxies/evidence slots. It does not fabricate or retrieve restricted data.
    """

    def __init__(self, output_file: str | Path | None = None, heuristic_file: str | Path | None = None):
        self.output_file = Path(output_file) if output_file else ARTIFACTS / "galactic_synthesis_resolution.json"
        self.heuristic_file = Path(heuristic_file) if heuristic_file else ARTIFACTS / "consensus_heuristics.json"
        self.output_file.parent.mkdir(parents=True, exist_ok=True)
        self.heuristic_file.parent.mkdir(parents=True, exist_ok=True)

    def resolve_contradiction(self, logical_path: Any, discrepancy_report: dict[str, Any] | list[dict[str, Any]], *, save: bool = True) -> SynthesisResolution:
        missing = self.identify_missing_data_points(logical_path, discrepancy_report)
        proxy = self.query_authorized_evidence_gate_proxies(missing)
        refined = self.refine_logic_parameters(logical_path, proxy)
        reverification = self.trigger_reverification(refined)
        heuristic = None
        if reverification.get("consensus_reached"):
            heuristic = self.store_consensus_heuristic(logical_path, missing).to_dict()
        resolution = SynthesisResolution(
            version=VERSION,
            generated_at=datetime.now(timezone.utc).isoformat(),
            status="SYNTHESIS_CONSENSUS_REACHED" if reverification.get("consensus_reached") else "SYNTHESIS_NEEDS_REAL_EVIDENCE",
            logical_path=logical_path,
            contradiction_detected=True,
            missing_data_points=missing,
            harvesting_proxy=proxy.to_dict(),
            refined_logical_path=refined,
            reverification=reverification,
            consensus_heuristic=heuristic,
            output_file=str(self.output_file) if save else None,
        )
        if save:
            self.output_file.write_text(json.dumps(resolution.to_dict(), indent=2, sort_keys=True), encoding="utf-8")
        return resolution

    def identify_missing_data_points(self, logical_path: Any, discrepancy_report: dict[str, Any] | list[dict[str, Any]]) -> list[str]:
        text = json.dumps({"logical_path": logical_path, "discrepancy": discrepancy_report}, sort_keys=True, default=str).lower()
        missing: list[str] = []
        # External evidence E01-E06 schema fields.
        if any(term in text for term in ["external_evidence_missing", "externally validated", "official score", "fully ready"]):
            for gate, fields in REQUIRED_SCHEMAS.items():
                for field in fields:
                    label = f"{gate}.{field}"
                    if label not in missing:
                        missing.append(label)
        # Public deployment E07-E11 fields.
        for gate, requirements in E07_E11_REQUIREMENTS.items():
            if gate.lower() in text or any(keyword in text for keyword in ["provider", "deployment", "security", "legal", "privacy", "pilot", "telemetry", "production"]):
                for req in requirements:
                    label = f"{gate}.{req}"
                    if label not in missing:
                        missing.append(label)
        if not missing:
            missing.append("general.real_evidence_or_no_overclaim_revision")
        return missing

    def query_authorized_evidence_gate_proxies(self, missing_data_points: list[str]) -> HarvestingProxyResult:
        slots: list[str] = []
        for item in missing_data_points:
            gate = item.split(".", 1)[0]
            safe_name = item.replace(".", "__").replace(" ", "_").replace("/", "_")
            slots.append(f"artifacts/evidence_slots/{safe_name}.json")
        slot_dir = ARTIFACTS / "evidence_slots"
        slot_dir.mkdir(parents=True, exist_ok=True)
        for slot in slots:
            target = ROOT / slot
            if not target.exists():
                target.parent.mkdir(parents=True, exist_ok=True)
                target.write_text(json.dumps({
                    "status": "real_artifact_required",
                    "field": slot,
                    "note": "template only; not evidence",
                }, indent=2), encoding="utf-8")
        return HarvestingProxyResult(
            proxy_name="AuthorizedMetadataHarvestingProxy",
            authorized_scope="local schema/template harvesting only",
            missing_data_points=missing_data_points,
            local_artifact_slots=slots,
            fetched_real_external_data=False,
            notes=[
                "Generated local artifact slots for missing metadata.",
                "No external systems were queried and no credentials were accessed.",
                "Templates do not satisfy evidence gates until real artifacts are attached.",
            ],
        )

    def refine_logic_parameters(self, logical_path: Any, proxy: HarvestingProxyResult) -> dict[str, Any]:
        return {
            "original_path_signature": self._signature(logical_path, proxy.missing_data_points),
            "refined_claim": "NO-GO: local synthesis prepared evidence slots only; launch remains blocked until real artifacts are attached.",
            "logic_constraints": [
                "no readiness claim without completed evidence gates",
                "no launch claim without E07-E11 artifacts",
                "treat harvesting proxy templates as requirements, not proof",
            ],
            "required_evidence_slots": proxy.local_artifact_slots,
            "launch_validated": False,
        }

    def trigger_reverification(self, refined_logical_path: dict[str, Any]) -> dict[str, Any]:
        from acadiar.galactic.consensus import GalacticConsensusEngine

        # Reverify the safe revised claim. This can reach consensus because it no
        # longer overclaims readiness; it records requirements and NO-GO status.
        result = GalacticConsensusEngine(ARTIFACTS / "galactic_synthesis_reverification.json").verify_via_consensus(
            refined_logical_path,
            nodes=["Logic_Node", "Evidence_Node"],
        )
        return result.to_dict()

    def store_consensus_heuristic(self, logical_path: Any, missing_data_points: list[str]) -> ConsensusHeuristic:
        existing: list[dict[str, Any]] = []
        if self.heuristic_file.exists():
            try:
                existing = json.loads(self.heuristic_file.read_text(encoding="utf-8"))
            except json.JSONDecodeError:
                existing = []
        signature = self._signature(logical_path, missing_data_points)
        heuristic = ConsensusHeuristic(
            id=f"CH-{abs(hash(signature)) % 10_000_000:07d}",
            contradiction_signature=signature,
            resolution_rule="When Logic wants readiness but Evidence lacks artifacts, revise to NO-GO plus explicit evidence slots.",
            evidence_requirements=missing_data_points,
            stored_at=datetime.now(timezone.utc).isoformat(),
        )
        # Replace existing heuristic with same signature to keep deterministic drift guard.
        existing = [h for h in existing if h.get("contradiction_signature") != signature]
        existing.append(heuristic.to_dict())
        self.heuristic_file.write_text(json.dumps(existing, indent=2, sort_keys=True), encoding="utf-8")
        return heuristic

    def _signature(self, logical_path: Any, missing_data_points: list[str]) -> str:
        data = {
            "path_terms": sorted(set(str(logical_path).lower().replace("_", " ").split()))[:40],
            "missing_prefixes": sorted(set(item.split(".", 1)[0] for item in missing_data_points)),
        }
        return json.dumps(data, sort_keys=True)


def resolve_contradiction(logical_path: Any, discrepancy_report: dict[str, Any] | list[dict[str, Any]]) -> dict[str, Any]:
    return SynthesisNode().resolve_contradiction(logical_path, discrepancy_report).to_dict()
