from pathlib import Path

from acadiar.runtime.control_plane import run_control_plane
from acadiar.runtime.omni_camera_event_horizon import (
    CameraSignal,
    NoIdentityVisionFirewall,
    OmniCameraEventHorizonEngine,
)


def test_omni_camera_blueprint_defines_ultra_runtime():
    blueprint = OmniCameraEventHorizonEngine().blueprint()
    assert blueprint["name"] == "ACADIAR OMNI-CAMERA EVENT HORIZON ENGINE"
    assert blueprint["class"] == "privacy_preserving_global_camera_event_fusion_runtime"
    assert "Process events, not identities" in blueprint["core_law"]
    assert "changed features" in blueprint["instantaneous_model"] or "event-horizon" in blueprint["instantaneous_model"]


def test_ranked_abilities_include_ultra_plus_33_more():
    abilities = OmniCameraEventHorizonEngine().ranked_abilities()
    assert len(abilities) == 34
    assert abilities[0]["rank"] == 0
    assert abilities[0]["name"] == "ACADIAR OMNI-CAMERA EVENT HORIZON ENGINE"
    assert abilities[0]["rarity"] == "ULTRA"
    assert abilities[-1]["rank"] == 33
    assert abilities[-1]["name"] == "Aggregate Snapshot Summarizer"
    ranks = [ability["rank"] for ability in abilities]
    assert ranks == list(range(34))


def test_no_identity_firewall_blocks_identity_and_private_sources():
    signal = CameraSignal(
        camera_id="bad-1",
        country_code="US",
        source_url="private://camera",
        timestamp="2026-07-01T00:00:00Z",
        frame_hash="abc",
        aggregate_features={"traffic_density": 50},
        source_public=False,
        terms_allowed=False,
        contains_face_data=True,
        contains_plate_data=True,
        tracks_individual=True,
    )
    result = NoIdentityVisionFirewall().inspect(signal)
    assert result["allowed"] is False
    assert "non_public_source" in result["violations"]
    assert "terms_not_allowed" in result["violations"]
    assert "face_data_detected" in result["violations"]
    assert "plate_data_detected" in result["violations"]
    assert "individual_tracking_detected" in result["violations"]


def test_engine_processes_delta_only_aggregate_events():
    engine = OmniCameraEventHorizonEngine()
    signals = [
        CameraSignal(
            camera_id="US-1",
            country_code="US",
            source_url="registry://public",
            timestamp="2026-07-01T00:00:00Z",
            frame_hash="h1",
            aggregate_features={"traffic_density": 90, "incident_probability": 0.2},
        ),
        CameraSignal(
            camera_id="CA-1",
            country_code="CA",
            source_url="registry://public",
            timestamp="2026-07-01T00:00:00Z",
            frame_hash="h2",
            aggregate_features={"traffic_density": 40, "incident_probability": 0.1},
        ),
    ]
    result = engine.process(signals=signals, previous_hashes={"CA-1": "h2"})
    assert result["omni_camera_event_horizon"] is True
    assert result["signals_received"] == 2
    assert result["signals_accepted"] == 1
    assert result["signals_unchanged"] == 1
    assert result["unchanged_camera_ids"] == ["CA-1"]
    assert result["events"][0]["priority"] == "HIGH"
    assert result["events"][0]["raw_frame_stored"] is False
    assert result["events"][0]["identity_data_removed"] is True
    assert result["global_event_lattice"]["delta_event_count"] == 1
    assert Path(result["receipt"]).exists()


def test_engine_blocks_forbidden_camera_signals():
    signal = CameraSignal(
        camera_id="blocked",
        country_code="GB",
        source_url="registry://public",
        timestamp="2026-07-01T00:00:00Z",
        frame_hash="blocked-hash",
        aggregate_features={"traffic_density": 99, "incident_probability": 1.0},
        contains_plate_data=True,
    )
    result = OmniCameraEventHorizonEngine().process(signals=[signal])
    assert result["signals_received"] == 1
    assert result["signals_accepted"] == 0
    assert result["signals_blocked"] == 1
    assert result["events"] == []
    assert result["safety_boundary"]["license_plate_recognition"] is False
    assert result["safety_boundary"]["aggregate_events_only"] is True


def test_engine_synthetic_registry_mode_is_dry_run_and_safe():
    result = OmniCameraEventHorizonEngine().process()
    assert result["mode"] == "LIVE_INGESTION_DISABLED_DRY_RUN"
    assert result["signals_received"] == 12
    assert result["signals_accepted"] == 12
    assert result["instant_processing_model"]["delta_only"] is True
    assert result["instant_processing_model"]["raw_video_full_pull"] is False
    assert result["safety_boundary"]["face_recognition"] is False
    assert result["safety_boundary"]["individual_tracking"] is False
    assert result["safety_boundary"]["raw_frame_storage"] is False


def test_control_plane_exposes_omni_camera_event_horizon():
    result = run_control_plane(
        activate_public_traffic_camera_mesh=True,
        activate_omni_camera_event_horizon=True,
        operator_gate=True,
    )
    omni = result["omni_camera_event_horizon"]
    assert omni["omni_camera_event_horizon"] is True
    assert omni["name"] == "ACADIAR OMNI-CAMERA EVENT HORIZON ENGINE"
    assert len(omni["ranked_abilities"]) == 34
    assert omni["safety_boundary"]["public_access_only"] is True
    assert omni["safety_boundary"]["private_camera_access"] is False
