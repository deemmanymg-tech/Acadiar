from pathlib import Path

from acadiar.runtime.control_plane import run_control_plane
from acadiar.runtime.public_traffic_camera_mesh import (
    GlobalPublicTrafficCameraMesh,
    WORLD_COUNTRY_CODES,
)


def test_traffic_camera_mesh_blueprint_declares_privacy_boundary():
    blueprint = GlobalPublicTrafficCameraMesh().blueprint()
    assert blueprint["name"] == "ACADIAR GLOBAL PUBLIC TRAFFIC CAMERA MESH"
    assert blueprint["class"] == "public_read_only_traffic_camera_discovery_and_registry_layer"
    assert "No face recognition" in blueprint["core_boundary"]
    assert "national_access_points_and_DATEX_II" in blueprint["global_source_families"]
    assert "511_traveller_information_services" in blueprint["global_source_families"]


def test_traffic_camera_mesh_maps_each_country_code():
    mesh = GlobalPublicTrafficCameraMesh()
    plans = mesh.all_country_plans()
    assert len(plans) == len(WORLD_COUNTRY_CODES)
    assert len(plans) >= 240
    assert {plan.country_code for plan in plans} == set(WORLD_COUNTRY_CODES)
    for plan in plans:
        assert plan.access_mode == "PUBLIC_READ_ONLY_CACHE_FIRST_RATE_LIMITED"
        assert "face recognition" in plan.forbidden_use
        assert "license plate recognition" in plan.forbidden_use
        assert "traffic flow awareness" in plan.allowed_use


def test_traffic_camera_mesh_curated_country_routes():
    mesh = GlobalPublicTrafficCameraMesh()
    us = mesh.country_plan("US")
    ca = mesh.country_plan("CA")
    gb = mesh.country_plan("GB")
    sg = mesh.country_plan("SG")
    assert us.source_family == "511_and_state_city_open_data"
    assert ca.source_family == "provincial_511_and_open_government"
    assert gb.source_family == "national_highways_local_authorities_and_open_transport_data"
    assert sg.source_family == "land_transport_authority_open_data"
    assert us.confidence_0_100 >= 90
    assert ca.confidence_0_100 >= 90


def test_traffic_camera_mesh_eu_datex_pattern():
    plan = GlobalPublicTrafficCameraMesh().country_plan("DE")
    assert "DATEX_II" in plan.source_family
    assert any("National Access Point" in item for item in plan.discovery_pattern)
    assert any("DATEX II" in item for item in plan.discovery_pattern)
    assert plan.confidence_0_100 == 84


def test_traffic_camera_mesh_generic_country_discovery_is_safe():
    plan = GlobalPublicTrafficCameraMesh().country_plan("BR")
    assert plan.source_family == "official_transport_agency_and_city_open_data_discovery"
    assert plan.confidence_0_100 == 65
    assert "generic country discovery required; do not assume a live feed exists" in plan.notes
    assert "private camera access" in plan.forbidden_use
    assert "credential bypass" in plan.forbidden_use


def test_traffic_camera_global_registry_privacy_and_limits():
    registry = GlobalPublicTrafficCameraMesh().global_registry()
    assert registry["traffic_camera_mesh"] is True
    assert registry["country_count"] == len(WORLD_COUNTRY_CODES)
    assert registry["privacy_and_safety_boundary"]["public_access_only"] is True
    assert registry["privacy_and_safety_boundary"]["no_face_recognition"] is True
    assert registry["privacy_and_safety_boundary"]["no_license_plate_recognition"] is True
    assert registry["privacy_and_safety_boundary"]["no_individual_tracking"] is True
    assert registry["privacy_and_safety_boundary"]["no_bulk_scraping"] is True
    assert any("DATEX II" in reason for reason in registry["why_it_works"])
    assert any("Not every country" in limit for limit in registry["known_limits"])


def test_traffic_camera_connection_plan_is_dry_run_registry_only():
    plan = GlobalPublicTrafficCameraMesh().connection_plan()
    assert plan["public_traffic_camera_mesh"] is True
    assert plan["mode"] == "LIVE_HTTP_READY_BUT_DISABLED"
    assert plan["connection_contract"]["default"] == "dry_run_country_registry_only"
    assert "face recognition" in plan["connection_contract"]["forbidden"]
    assert "license plate recognition" in plan["connection_contract"]["forbidden"]
    assert "official public camera metadata lookup" in plan["connection_contract"]["allowed"]
    assert Path(plan["receipt"]).exists()


def test_control_plane_exposes_public_traffic_camera_mesh():
    result = run_control_plane(activate_public_traffic_camera_mesh=True, operator_gate=True)
    mesh = result["public_traffic_camera_mesh"]
    assert mesh["public_traffic_camera_mesh"] is True
    assert mesh["registry"]["country_count"] == len(WORLD_COUNTRY_CODES)
    assert mesh["registry"]["privacy_and_safety_boundary"]["no_individual_tracking"] is True
