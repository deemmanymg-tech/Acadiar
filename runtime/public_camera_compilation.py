from __future__ import annotations

import hashlib
import json
from dataclasses import asdict, dataclass
from datetime import datetime, timezone
from typing import Any

from acadiar.mnemos.evidence_store import EvidenceStore
from acadiar.runtime.public_traffic_camera_mesh import GlobalPublicTrafficCameraMesh, WORLD_COUNTRY_CODES


PUBLIC_CAMERA_COMPILATION_BLUEPRINT = {
    "name": "ACADIAR ABSOLUTE PUBLIC CAMERA COMPILATION MANAGER",
    "class": "largest_safe_public_camera_registry_and_individual_camera_management_layer",
    "purpose": "Compile the largest safe registry of public camera source plans and manage individual public camera metadata, health, schedules, and aggregate event permissions.",
    "core_boundary": "Manage registry records, not physical cameras. Access means lawful public read-only metadata/event retrieval; it never means private access, camera control, credential bypass, identity recognition, or bulk scraping.",
    "absolute_access_translation": "absolute means exhaustive public-source discovery coverage and per-camera registry governance, not unrestricted access or control.",
}


@dataclass(frozen=True)
class PublicCameraRecord:
    camera_id: str
    country_code: str
    source_family: str
    public_url: str
    owner_type: str
    access_mode: str
    terms_status: str
    status: str
    trust_score_0_100: int
    allowed_operations: list[str]
    forbidden_operations: list[str]
    last_checked: str
    record_hash: str


class PublicCameraCompilationManager:
    """Largest safe public-camera compilation and individual-record manager.

    This manager does not control cameras. It creates and manages a registry of
    public camera records and per-camera metadata: source family, trust score,
    allowed operations, forbidden operations, freshness status, and schedules.
    """

    def __init__(self, evidence_store: EvidenceStore | None = None):
        self.evidence_store = evidence_store or EvidenceStore()
        self.traffic_mesh = GlobalPublicTrafficCameraMesh()

    def blueprint(self) -> dict[str, Any]:
        return PUBLIC_CAMERA_COMPILATION_BLUEPRINT

    def _hash(self, payload: Any) -> str:
        return hashlib.sha256(json.dumps(payload, sort_keys=True, default=str).encode("utf-8")).hexdigest()

    def _record_for_country(self, country_code: str, slot: int = 0) -> PublicCameraRecord:
        plan = self.traffic_mesh.country_plan(country_code)
        camera_id = f"{country_code}-PUBLIC-CAMERA-REGISTRY-{slot:04d}"
        now = datetime.now(timezone.utc).isoformat()
        base = {
            "camera_id": camera_id,
            "country_code": country_code,
            "source_family": plan.source_family,
            "slot": slot,
            "confidence": plan.confidence_0_100,
        }
        trust = min(99, max(50, plan.confidence_0_100))
        if plan.source_family == "official_transport_agency_and_city_open_data_discovery":
            status = "DISCOVERY_REQUIRED"
        elif plan.confidence_0_100 >= 90:
            status = "PUBLIC_SOURCE_FAMILY_HIGH_CONFIDENCE"
        else:
            status = "PUBLIC_SOURCE_FAMILY_MAPPED"
        return PublicCameraRecord(
            camera_id=camera_id,
            country_code=country_code,
            source_family=plan.source_family,
            public_url=f"registry://public-camera/{country_code}/{slot}",
            owner_type="public_transport_or_open_data_source_family",
            access_mode="PUBLIC_READ_ONLY_METADATA_AND_AGGREGATE_EVENTS",
            terms_status="VERIFY_BEFORE_LIVE_ACCESS",
            status=status,
            trust_score_0_100=trust,
            allowed_operations=[
                "register_public_source_metadata",
                "check_source_freshness_when_terms_allow",
                "schedule_cache_first_poll",
                "extract_aggregate_road_condition_features",
                "write_attribution_receipt",
                "quarantine_stale_or_terms_unknown_record",
            ],
            forbidden_operations=[
                "control_camera",
                "pan_tilt_zoom",
                "change_camera_settings",
                "access_private_camera",
                "credential_bypass",
                "bulk_scrape_images",
                "face_recognition",
                "license_plate_recognition",
                "individual_or_vehicle_tracking",
            ],
            last_checked=now,
            record_hash=self._hash(base),
        )

    def compile_largest_public_registry(self, records_per_country: int = 1) -> dict[str, Any]:
        records = []
        for code in WORLD_COUNTRY_CODES:
            for slot in range(records_per_country):
                records.append(self._record_for_country(code, slot))
        registry = [asdict(record) for record in records]
        source_family_counts: dict[str, int] = {}
        status_counts: dict[str, int] = {}
        for record in registry:
            source_family_counts[record["source_family"]] = source_family_counts.get(record["source_family"], 0) + 1
            status_counts[record["status"]] = status_counts.get(record["status"], 0) + 1
        payload = {
            "public_camera_compilation": True,
            "name": PUBLIC_CAMERA_COMPILATION_BLUEPRINT["name"],
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "records_per_country": records_per_country,
            "country_count": len(WORLD_COUNTRY_CODES),
            "camera_record_count": len(records),
            "registry_hash": self._hash(registry),
            "source_family_counts": source_family_counts,
            "status_counts": status_counts,
            "records": registry,
            "largest_safe_compilation_strategy": [
                "country-by-country ISO registry coverage",
                "official transport agency discovery first",
                "National Access Point and DATEX II discovery where applicable",
                "511 and open-data discovery where applicable",
                "city/regional open-data discovery",
                "terms-approved public webcam fallback only when official sources are absent",
            ],
            "safety_boundary": self.safety_boundary(),
        }
        receipt = self.evidence_store.put("public_camera_compilation", payload)
        return {**payload, "receipt": receipt}

    def manage_individual_camera(self, record: PublicCameraRecord | dict[str, Any], operation: str) -> dict[str, Any]:
        data = asdict(record) if isinstance(record, PublicCameraRecord) else dict(record)
        allowed = set(data.get("allowed_operations", []))
        forbidden = set(data.get("forbidden_operations", []))
        if operation in forbidden:
            decision = "DENIED_FORBIDDEN_CAMERA_OPERATION"
            effect = "NO_ACTION"
        elif operation in allowed:
            decision = "MANAGEMENT_OPERATION_ALLOWED_ON_REGISTRY_RECORD"
            effect = "METADATA_ONLY"
        else:
            decision = "HELD_UNKNOWN_OPERATION"
            effect = "REQUIRES_TERMS_AND_SOURCE_REVIEW"
        payload = {
            "individual_camera_management": True,
            "camera_id": data.get("camera_id"),
            "country_code": data.get("country_code"),
            "operation": operation,
            "decision": decision,
            "effect": effect,
            "physical_camera_control": False,
            "private_access": False,
            "identity_processing": False,
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "safety_boundary": self.safety_boundary(),
        }
        receipt = self.evidence_store.put("individual_public_camera_management", payload)
        return {**payload, "receipt": receipt}

    def absolute_access_powers(self) -> dict[str, Any]:
        return {
            "absolute_public_access_powers": True,
            "translation": PUBLIC_CAMERA_COMPILATION_BLUEPRINT["absolute_access_translation"],
            "powers": [
                "global_public_camera_source_family_discovery",
                "per_country_registry_generation",
                "per_camera_metadata_governance",
                "terms_status_tracking",
                "trust_score_assignment",
                "cache_first_poll_scheduling",
                "stale_feed_quarantine",
                "aggregate_event_permissioning",
                "source_attribution_receipts",
                "no_identity_firewall_binding",
            ],
            "explicit_non_powers": [
                "camera_control",
                "pan_tilt_zoom",
                "settings_changes",
                "private_camera_access",
                "credential_bypass",
                "bulk_scraping",
                "face_recognition",
                "license_plate_recognition",
                "tracking_individuals_or_vehicles",
            ],
        }

    def safety_boundary(self) -> dict[str, bool]:
        return {
            "public_access_only": True,
            "read_only": True,
            "registry_management_only": True,
            "physical_camera_control": False,
            "pan_tilt_zoom_control": False,
            "settings_control": False,
            "private_camera_access": False,
            "credential_bypass": False,
            "bulk_scraping": False,
            "face_recognition": False,
            "license_plate_recognition": False,
            "individual_tracking": False,
            "vehicle_tracking": False,
            "aggregate_events_only": True,
        }
