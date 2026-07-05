from acadiar.core.config import AcadiarConfig, ScanMode
from acadiar.core.safety_contract import SafetyContract
from acadiar.aegis.sandbox_boundary import enforce_sandbox
from acadiar.argus.repo_map import RepoMap
from acadiar.runtime.control_plane import run_control_plane


def test_internal_mode_denies_network_operations():
    config = AcadiarConfig(scan_mode=ScanMode.INTERNAL)
    result = enforce_sandbox({"external_targeting": True, "http_request": True, "dns_resolution": True}, config)
    assert not result["allowed"]
    assert "external_targeting" in result["denied"]
    assert "http_request" in result["denied"]
    assert "dns_resolution" in result["denied"]


def test_external_mode_requires_operator_gate_and_network_approval():
    config = AcadiarConfig(scan_mode=ScanMode.EXTERNAL)
    failures = SafetyContract(config).assert_safe_defaults()
    assert "external scan requires operator_gate" in failures
    assert "external scan requires network_approved" in failures


def test_external_mode_allows_network_only_when_explicitly_gated():
    config = AcadiarConfig(
        scan_mode=ScanMode.EXTERNAL,
        operator_gate=True,
        network_approved=True,
        external_targeting=True,
    )
    result = enforce_sandbox({"external_targeting": True, "http_request": True}, config)
    assert result["allowed"]
    assert result["external_scan_enabled"]


def test_external_mode_still_denies_secret_validation_and_payload_execution():
    config = AcadiarConfig(
        scan_mode=ScanMode.EXTERNAL,
        operator_gate=True,
        network_approved=True,
        external_targeting=True,
    )
    result = enforce_sandbox({"credential_validation": True, "real_payload_execution": True}, config)
    assert not result["allowed"]
    assert "real_payload_execution" in result["denied"]


def test_repo_map_reports_scan_mode():
    config = AcadiarConfig(scan_mode=ScanMode.INTERNAL)
    scan = RepoMap('.', config=config).scan()
    assert scan["scan_mode"] == "internal"
    assert scan["external_scan_enabled"] is False


def test_control_plane_internal_external_target_is_denied():
    result = run_control_plane(external_target="https://github.com/deemmanymg-tech/Acadiar")
    assert result["external_scan"]["status"] == "DENIED"


def test_control_plane_external_gated_returns_stub_not_network_io():
    result = run_control_plane(
        scan_mode="external",
        operator_gate=True,
        network_approved=True,
        external_target="https://github.com/deemmanymg-tech/Acadiar",
    )
    assert result["external_scan"]["status"] == "NETWORK_APPROVED_STUB"
    assert result["scan_policy"]["external_scan_enabled"] is True
