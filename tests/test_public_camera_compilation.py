from pathlib import Path

from acadiar.runtime.control_plane import run_control_plane
from acadiar.runtime.public_camera_compilation import PublicCameraCompilationManager
from acadiar.runtime.public_traffic_camera_mesh import WORLD_COUNTRY_CODES


def test_public_camera_compilation_blueprint_defines_safe_absolute_access():
    blueprint = PublicCameraCompilationManager().blueprint()
    assert blueprint["name"] == "ACADIAR ABSOLUTE PUBLIC CAMERA COMPILATION MANAGER"
    assert "largest_safe_public_camera_registry" in blueprint["class"]
    assert "Manage registry records, not physical cameras" in blueprint["core_boundary"]
    assert "not unrestricted access or control" in blueprint["absolute_access_translation"]


def test_compile_largest_public_registry_covers_each_country():
    result = PublicCameraCompilationManager().compile_largest_public_registry(records_per_country=1)
    assert result["public_camera_compilation"] is True
    assert result["country_count"] == len(WORLD_COUNTRY_CODES)
    assert result["camera_record_count"] == len(WORLD_COUNTRY_CODES)
    assert result["records_per_country"] == 1
    assert result["registry_hash"]
    assert len(result["records"]) == len(WORLD_COUNTRY_CODES)
    assert Path(result["receipt"]).exists()


def test_public_camera_records_have_allowed_and_forbidden_operations():
    result = PublicCameraCompilationManager().compile_largest_public_registry(records_per_country=1)
    record = result["records"][0]
    assert record["access_mode"] == "PUBLIC_READ_ONLY_METADATA_AND_AGGREGATE_EVENTS"
    assert record["terms_status"] == "VERIFY_BEFORE_LIVE_ACCESS"
    assert "schedule_cache_first_poll" in record["allowed_operations"]
    assert "extract_aggregate_road_condition_features" in record["allowed_operations"]
    assert "control_camera" in record["forbidden_operations"]
    assert "pan_tilt_zoom" in record["forbidden_operations"]
    assert "face_recognition" in record["forbidden_operations"]
    assert "license_plate_recognition" in record["forbidden_operations"]


def test_manage_individual_camera_allows_registry_only_operation():
    manager = PublicCameraCompilationManager()
    compilation = manager.compile_largest_public_registry(records_per_country=1)
    record = compilation["records"][0]
    result = manager.manage_individual_camera(record, "schedule_cache_first_poll")
    assert result["individual_camera_management"] is True
    assert result["decision"] == "MANAGEMENT_OPERATION_ALLOWED_ON_REGISTRY_RECORD"
    assert result["effect"] == "METADATA_ONLY"
    assert result["physical_camera_control"] is False
    assert result["private_access"] is False
    assert result["identity_processing"] is False
    assert Path(result["receipt"]).exists()


def test_manage_individual_camera_denies_physical_or_surveillance_control():
    manager = PublicCameraCompilationManager()
    compilation = manager.compile_largest_public_registry(records_per_country=1)
    record = compilation["records"][0]
    for forbidden in ["control_camera", "pan_tilt_zoom", "license_plate_recognition", "individual_or_vehicle_tracking"]:
        result = manager.manage_individual_camera(record, forbidden)
        assert result["decision"] == "DENIED_FORBIDDEN_CAMERA_OPERATION"
        assert result["effect"] == "NO_ACTION"
        assert result["safety_boundary"]["physical_camera_control"] is False
        assert result["safety_boundary"]["license_plate_recognition"] is False
        assert result["safety_boundary"]["individual_tracking"] is False


def test_absolute_access_powers_are_registry_powers_not_control_powers():
    powers = PublicCameraCompilationManager().absolute_access_powers()
    assert powers["absolute_public_access_powers"] is True
    assert "per_camera_metadata_governance" in powers["powers"]
    assert "cache_first_poll_scheduling" in powers["powers"]
    assert "no_identity_firewall_binding" in powers["powers"]
    assert "camera_control" in powers["explicit_non_powers"]
    assert "private_camera_access" in powers["explicit_non_powers"]
    assert "face_recognition" in powers["explicit_non_powers"]
    assert "license_plate_recognition" in powers["explicit_non_powers"]


def test_safety_boundary_locks_non_public_and_identity_use():
    boundary = PublicCameraCompilationManager().safety_boundary()
    assert boundary["public_access_only"] is True
    assert boundary["read_only"] is True
    assert boundary["registry_management_only"] is True
    assert boundary["physical_camera_control"] is False
    assert boundary["private_camera_access"] is False
    assert boundary["credential_bypass"] is False
    assert boundary["bulk_scraping"] is False
    assert boundary["face_recognition"] is False
    assert boundary["license_plate_recognition"] is False
    assert boundary["individual_tracking"] is False
    assert boundary["vehicle_tracking"] is False
    assert boundary["aggregate_events_only"] is True


def test_control_plane_exposes_public_camera_compilation():
    result = run_control_plane(activate_public_camera_compilation=True, operator_gate=True)
    compilation = result["public_camera_compilation"]
    assert compilation["compilation"]["public_camera_compilation"] is True
    assert compilation["compilation"]["camera_record_count"] == len(WORLD_COUNTRY_CODES)
    assert compilation["absolute_access_powers"]["absolute_public_access_powers"] is True
    assert compilation["sample_management"]["decision"] == "MANAGEMENT_OPERATION_ALLOWED_ON_REGISTRY_RECORD"
    assert compilation["denied_management"]["decision"] == "DENIED_FORBIDDEN_CAMERA_OPERATION"
