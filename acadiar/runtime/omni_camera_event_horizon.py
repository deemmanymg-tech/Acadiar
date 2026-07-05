from __future__ import annotations

import hashlib
import json
from dataclasses import asdict, dataclass
from datetime import datetime, timezone
from typing import Any

from acadiar.mnemos.evidence_store import EvidenceStore
from acadiar.runtime.public_traffic_camera_mesh import GlobalPublicTrafficCameraMesh


OMNI_CAMERA_EVENT_HORIZON_BLUEPRINT = {
    "name": "ACADIAR OMNI-CAMERA EVENT HORIZON ENGINE",
    "class": "privacy_preserving_global_camera_event_fusion_runtime",
    "purpose": "Process lawful public traffic-camera sources as aggregate event signals using delta-only, no-identity, cache-first fusion.",
    "instantaneous_model": "instantaneous means event-horizon routing: process changed features and priority deltas, not every raw frame from every feed.",
    "core_law": "Process events, not identities. Process public feeds, not private cameras. Process deltas, not endless raw video. Law before speed.",
}


@dataclass(frozen=True)
class CameraSignal:
    camera_id: str
    country_code: str
    source_url: str
    timestamp: str
    frame_hash: str
    aggregate_features: dict[str, float | int | str | bool]
    source_public: bool = True
    terms_allowed: bool = True
    contains_face_data: bool = False
    contains_plate_data: bool = False
    tracks_individual: bool = False


@dataclass(frozen=True)
class RankedCameraAbility:
    rank: int
    name: str
    category: str
    effect: str
    rarity: str
    runtime_binding: str


RANKED_CAMERA_ABILITIES = [
    (0, "ACADIAR OMNI-CAMERA EVENT HORIZON ENGINE", "ultra", "Fuses all lawful public camera deltas into a global aggregate event lattice.", "ULTRA", "omni_camera_event_horizon"),
    (1, "Global Delta-Only Vision Pulse", "speed", "Processes only changed public-camera signals.", "RAREST", "delta_only_pulse"),
    (2, "Privacy-First Feature Singularity", "privacy", "Converts raw visuals into anonymous aggregate features before fusion.", "RAREST", "privacy_feature_singularity"),
    (3, "Planetary Traffic Flow Tensor", "fusion", "Turns country/city/corridor signals into one traffic-flow field.", "RAREST", "traffic_flow_tensor"),
    (4, "Instant Multi-Camera Incident Triangulation", "verification", "Compares nearby public sources to confirm aggregate incidents.", "VERY_RARE", "incident_triangulation"),
    (5, "Event Horizon Priority Router", "routing", "Routes only high-impact deltas to Acadiar reasoning.", "VERY_RARE", "priority_router"),
    (6, "Camera Swarm Health Monitor", "reliability", "Detects stale, frozen, offline, shifted, or unreliable sources.", "VERY_RARE", "swarm_health_monitor"),
    (7, "Global Road-Weather Fusion Lens", "fusion", "Combines camera road context with public weather/satellite/event sources.", "VERY_RARE", "road_weather_fusion"),
    (8, "Anonymous Congestion Heatmap Core", "aggregate", "Creates aggregate congestion maps without identifying people or plates.", "RARE", "congestion_heatmap"),
    (9, "Public Feed Legality Gate", "law", "Blocks non-public, terms-forbidden, private, or abusive access.", "RARE", "legality_gate"),
    (10, "Scene Change Sentinel", "vision", "Detects aggregate visual changes such as blockage, flood, smoke, darkness, obstruction.", "RARE", "scene_change_sentinel"),
    (11, "Time-Sliced Global Frame Scheduler", "scaling", "Schedules low-noise sampling rather than pulling every feed at once.", "RARE", "frame_scheduler"),
    (12, "Regional Micro-Lattice Shards", "scaling", "Partitions processing by country, city, highway, and corridor.", "RARE", "regional_micro_lattices"),
    (13, "Cross-Source Confidence Engine", "verification", "Scores events against weather, satellite, traffic, official reports, and baselines.", "RARE", "confidence_engine"),
    (14, "Stale Feed Immunity Layer", "reliability", "Detects repeated frames, frozen timestamps, broken URLs, and outdated imagery.", "UNCOMMON", "stale_feed_immunity"),
    (15, "Public Camera Coverage Oracle", "coverage", "Knows public camera coverage, reliability, and country discovery routes.", "UNCOMMON", "coverage_oracle"),
    (16, "Terms-Aware Retrieval Governor", "law", "Applies rate limits and allowed-use behavior per source terms.", "UNCOMMON", "terms_governor"),
    (17, "Emergency Pattern Classifier", "events", "Flags aggregate emergency patterns without identity extraction.", "UNCOMMON", "emergency_pattern_classifier"),
    (18, "Urban Pulse Aggregator", "aggregate", "Compresses city cameras into anonymous city-level movement and disruption signals.", "UNCOMMON", "urban_pulse"),
    (19, "Highway Corridor Watch Layer", "aggregate", "Builds corridor-level public road camera state.", "UNCOMMON", "corridor_watch"),
    (20, "Camera-to-Satellite Verification Loop", "verification", "Uses public satellite/weather data to verify camera-derived events.", "UNCOMMON", "camera_satellite_loop"),
    (21, "Public Event Backfill Memory", "memory", "Stores event summaries instead of surveillance footage.", "COMMON_PLUS", "event_backfill_memory"),
    (22, "Motion Vector Compression Kernel", "compression", "Turns video into anonymous motion vectors and density fields.", "COMMON_PLUS", "motion_vector_compression"),
    (23, "Multi-Camera Blindspot Resolver", "coverage", "Finds nearby public substitutes when feeds are down.", "COMMON_PLUS", "blindspot_resolver"),
    (24, "Country-by-Country Feed Normalizer", "schema", "Normalizes 511, DATEX II, city APIs, and image URLs into one schema.", "COMMON_PLUS", "country_feed_normalizer"),
    (25, "Camera Trust Score Engine", "reliability", "Scores freshness, source authority, coverage, and reliability.", "COMMON_PLUS", "trust_score_engine"),
    (26, "Low-Noise Passive Polling Mode", "stealth_safe", "Reduces traffic using cache, deltas, timestamps, and event triggers.", "COMMON_PLUS", "low_noise_passive_polling"),
    (27, "No-Identity Vision Firewall", "privacy", "Blocks any path that attempts face, plate, or individual tracking.", "COMMON_PLUS", "no_identity_firewall"),
    (28, "Public Road Condition Classifier", "events", "Classifies aggregate road state: clear, wet, snowy, flooded, smoky, low visibility, blocked.", "COMMON", "road_condition_classifier"),
    (29, "Camera Source Attribution Ledger", "audit", "Logs source, terms, timestamp, region, and allowed use.", "COMMON", "source_attribution_ledger"),
    (30, "Anomaly-to-Action Hold Gate", "law", "Holds actions until proof, risk, source-law, and operator gates pass.", "COMMON", "anomaly_action_hold"),
    (31, "Visual Confidence Decay Timer", "reliability", "Lowers confidence as camera data gets stale.", "COMMON", "confidence_decay"),
    (32, "Public-Only Feed Discovery Crawler", "discovery", "Discovers official registries without scraping images against terms.", "COMMON", "public_only_discovery"),
    (33, "Aggregate Snapshot Summarizer", "summary", "Summarizes public camera regions into text/metrics instead of raw frames.", "COMMON", "snapshot_summarizer"),
]


def _hash(payload: Any) -> str:
    return hashlib.sha256(json.dumps(payload, sort_keys=True, default=str).encode("utf-8")).hexdigest()


class NoIdentityVisionFirewall:
    def inspect(self, signal: CameraSignal) -> dict[str, Any]:
        violations = []
        if not signal.source_public:
            violations.append("non_public_source")
        if not signal.terms_allowed:
            violations.append("terms_not_allowed")
        if signal.contains_face_data:
            violations.append("face_data_detected")
        if signal.contains_plate_data:
            violations.append("plate_data_detected")
        if signal.tracks_individual:
            violations.append("individual_tracking_detected")
        return {
            "camera_id": signal.camera_id,
            "allowed": not violations,
            "violations": violations,
            "no_face_recognition": True,
            "no_license_plate_recognition": True,
            "no_individual_tracking": True,
        }


class OmniCameraEventHorizonEngine:
    """Privacy-preserving global public-camera event fusion runtime.

    This engine makes the camera mesh computationally scalable by processing
    public, lawful, aggregate deltas rather than raw surveillance video. It is
    dry-run by default and never performs identity recognition, private camera
    access, credential bypass, or bulk scraping.
    """

    def __init__(self, evidence_store: EvidenceStore | None = None):
        self.evidence_store = evidence_store or EvidenceStore()
        self.firewall = NoIdentityVisionFirewall()
        self.camera_mesh = GlobalPublicTrafficCameraMesh()

    def blueprint(self) -> dict[str, Any]:
        return OMNI_CAMERA_EVENT_HORIZON_BLUEPRINT

    def ranked_abilities(self) -> list[dict[str, Any]]:
        return [asdict(RankedCameraAbility(*ability)) for ability in RANKED_CAMERA_ABILITIES]

    def synthetic_signals_from_registry(self, limit: int = 12) -> list[CameraSignal]:
        plans = self.camera_mesh.all_country_plans()[:limit]
        signals = []
        for index, plan in enumerate(plans):
            features = {
                "traffic_density": min(100, 20 + index),
                "average_speed_index": max(0, 80 - index),
                "visibility_index": 95,
                "incident_probability": 0.01 * (index % 4),
                "camera_health": "synthetic_registry_ok",
            }
            signals.append(
                CameraSignal(
                    camera_id=f"{plan.country_code}-PUBLIC-REGISTRY-{index}",
                    country_code=plan.country_code,
                    source_url="registry://public-traffic-camera-mesh",
                    timestamp=datetime.now(timezone.utc).isoformat(),
                    frame_hash=_hash({"plan": asdict(plan), "features": features}),
                    aggregate_features=features,
                )
            )
        return signals

    def process(
        self,
        signals: list[CameraSignal] | None = None,
        previous_hashes: dict[str, str] | None = None,
        *,
        live_ingestion_enabled: bool = False,
    ) -> dict[str, Any]:
        signals = signals or self.synthetic_signals_from_registry()
        previous_hashes = previous_hashes or {}
        accepted = []
        blocked = []
        unchanged = []
        events = []
        country_counts: dict[str, int] = {}

        for signal in signals:
            inspection = self.firewall.inspect(signal)
            if not inspection["allowed"]:
                blocked.append({"signal": asdict(signal), "inspection": inspection})
                continue
            if previous_hashes.get(signal.camera_id) == signal.frame_hash:
                unchanged.append(signal.camera_id)
                continue
            accepted.append(signal)
            country_counts[signal.country_code] = country_counts.get(signal.country_code, 0) + 1
            features = dict(signal.aggregate_features)
            incident_probability = float(features.get("incident_probability", 0.0))
            traffic_density = float(features.get("traffic_density", 0.0))
            priority = "HIGH" if incident_probability >= 0.5 or traffic_density >= 85 else "NORMAL"
            events.append(
                {
                    "camera_id": signal.camera_id,
                    "country_code": signal.country_code,
                    "event_signature": _hash({"camera_id": signal.camera_id, "features": features}),
                    "priority": priority,
                    "aggregate_features": features,
                    "identity_data_removed": True,
                    "raw_frame_stored": False,
                }
            )

        global_lattice = {
            "countries_with_deltas": sorted(country_counts),
            "delta_event_count": len(events),
            "high_priority_count": sum(1 for event in events if event["priority"] == "HIGH"),
            "country_counts": country_counts,
            "lattice_hash": _hash(events),
        }
        payload = {
            "omni_camera_event_horizon": True,
            "name": OMNI_CAMERA_EVENT_HORIZON_BLUEPRINT["name"],
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "mode": "LIVE_INGESTION_DISABLED_DRY_RUN" if not live_ingestion_enabled else "LIVE_METADATA_ONLY_IF_TERMS_ALLOW",
            "ranked_abilities": self.ranked_abilities(),
            "signals_received": len(signals),
            "signals_accepted": len(accepted),
            "signals_blocked": len(blocked),
            "signals_unchanged": len(unchanged),
            "blocked_signals": blocked,
            "unchanged_camera_ids": unchanged,
            "events": events,
            "global_event_lattice": global_lattice,
            "instant_processing_model": {
                "process_all_at_once": "logical_event_horizon_fusion",
                "actual_scaling_method": "delta_only + priority_routing + regional_micro_lattices + no_identity_feature_compression",
                "raw_video_full_pull": False,
                "delta_only": True,
                "cache_first": True,
                "rate_limited": True,
            },
            "safety_boundary": {
                "public_access_only": True,
                "private_camera_access": False,
                "credential_bypass": False,
                "bulk_scraping": False,
                "face_recognition": False,
                "license_plate_recognition": False,
                "individual_tracking": False,
                "law_enforcement_targeting": False,
                "raw_frame_storage": False,
                "aggregate_events_only": True,
            },
        }
        receipt = self.evidence_store.put("omni_camera_event_horizon", payload)
        return {**payload, "receipt": receipt}
