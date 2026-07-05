from pathlib import Path

from acadiar.runtime.control_plane import run_control_plane
from acadiar.runtime.public_satellite_mesh import PublicSatelliteCoverageMesh


def test_public_satellite_mesh_blueprint_declares_data_only_boundary():
    blueprint = PublicSatelliteCoverageMesh().blueprint()
    assert blueprint["name"] == "ACADIAR PUBLIC SATELLITE COVERAGE MESH"
    assert blueprint["class"] == "public_open_data_satellite_connector_map"
    assert "cannot command" in blueprint["core_boundary"]
    assert "NASA_GIBS_GLOBAL_IMAGERY" in blueprint["global_coverage_strategy"]
    assert "CELESTRAK_PUBLIC_ORBITAL_ELEMENTS" in blueprint["global_coverage_strategy"]


def test_public_satellite_mesh_maps_global_provider_stack():
    mesh = PublicSatelliteCoverageMesh()
    providers = mesh.providers()
    provider_ids = {provider.provider_id for provider in providers}
    assert len(providers) >= 9
    assert "NASA_GIBS" in provider_ids
    assert "NASA_EARTHDATA" in provider_ids
    assert "COPERNICUS_SENTINEL" in provider_ids
    assert "NOAA_GMGSI" in provider_ids
    assert "NOAA_GOES" in provider_ids
    assert "EUMETSAT_GEORING" in provider_ids
    assert "JMA_HIMAWARI" in provider_ids
    assert "CELESTRAK_GP" in provider_ids
    assert "USGS_NASA_LANDSAT" in provider_ids


def test_public_satellite_mesh_verifies_why_each_provider_works():
    verification = PublicSatelliteCoverageMesh().verify_why_it_works()
    assert verification["works"] is True
    assert verification["global_coverage_score_0_100"] == 96
    assert len(verification["checks"]) >= 9
    for check in verification["checks"]:
        assert check["works_because"]
        assert check["public_access"]
        assert check["coverage"]
        assert check["not_control_channel"] is True


def test_public_satellite_mesh_global_coverage_layers_and_gaps():
    coverage = PublicSatelliteCoverageMesh().global_coverage_map()
    assert coverage["coverage_map"] == "ACADIAR_PUBLIC_SATELLITE_GLOBAL_COVERAGE_MAP_V1"
    assert coverage["provider_count"] >= 9
    assert "NASA_GIBS" in coverage["coverage_layers"]["global_imagery_backbone"]
    assert "NOAA_GMGSI" in coverage["coverage_layers"]["near_real_time_geostationary_ring_60n_60s"]
    assert "CELESTRAK_GP" in coverage["coverage_layers"]["orbital_awareness"]
    assert coverage["safety_boundary"]["satellite_command_control"] is False
    assert coverage["safety_boundary"]["rf_transmission"] is False
    assert coverage["safety_boundary"]["public_data_only"] is True
    assert "polar_geostationary_gap" in coverage["coverage_gaps"]


def test_public_satellite_mesh_connection_plan_is_dry_run_by_default():
    plan = PublicSatelliteCoverageMesh().connection_plan()
    assert plan["public_satellite_mesh"] is True
    assert plan["mode"] == "LIVE_HTTP_READY_BUT_DISABLED"
    assert plan["connection_contract"]["default"] == "dry_run_connection_plan_only"
    assert "satellite command and control" in plan["connection_contract"]["forbidden"]
    assert Path(plan["receipt"]).exists()


def test_control_plane_exposes_public_satellite_mesh():
    result = run_control_plane(activate_public_satellite_mesh=True, operator_gate=True)
    mesh = result["public_satellite_mesh"]
    assert mesh["public_satellite_mesh"] is True
    assert mesh["verification"]["works"] is True
    assert mesh["global_coverage_map"]["safety_boundary"]["tasking_satellites"] is False
