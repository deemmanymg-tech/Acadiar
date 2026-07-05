from acadiar.runtime.deep_audit import audit_repo, bottleneck_breakthrough_plan


def test_deep_audit_reviews_every_repo_file_and_tracks_no_change_list():
    result = audit_repo(".")
    assert result["deep_audit"] == "ACADIAR_FULL_REPO_DEEP_AUDIT_V1"
    assert result["files_reviewed"] >= 120
    assert result["files_improved"] >= 7
    assert result["files_reviewed_no_direct_change"] > result["files_improved"]
    assert result["parse_errors"] == []
    paths = {item["path"] for item in result["files"]}
    assert "acadiar/runtime/control_plane.py" in paths
    assert "docs/POWER_SKILLS_VALUATION.md" in paths


def test_deep_audit_logs_research_bottlenecks_and_breakthroughs():
    result = audit_repo(".")
    bottlenecks = {item["bottleneck"] for item in result["research_bottlenecks"]}
    assert "Agentic skill behavior layer" in bottlenecks
    assert "Observability gap for policy-violating successful calls" in bottlenecks
    plan = bottleneck_breakthrough_plan()
    assert "production proof" in plan["primary_bottleneck"]
    assert "Convert safety/maturity into executable CI checks." in plan["breakthrough"]
    assert "No independent security audit yet." in plan["remaining_real_world_limits"]
