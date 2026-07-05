from acadiar.runtime.valuation_report import acadiar_power_skills_valuation, repo_stats


def test_valuation_report_logs_power_skills_and_value():
    report = acadiar_power_skills_valuation(".")
    assert report["report"] == "ACADIAR_POWER_SKILLS_VALUATION_V1"
    assert report["maturity"]["aggregate_score"] == 99
    assert report["power_levels"]["defensive_containment"] == 99.0
    assert report["power_levels"]["emergency_countermeasure_posture"] == 9.9
    assert report["power_levels"]["offensive_destructive_capability"] == 0.0
    assert "emergency_countermeasure_9_9" in report["skills"]
    assert "valuation_reporting" in report["skills"]
    assert report["valuation_usd"]["current_sandbox_prototype_ip"] == "150000-400000"
    assert "not_destructive_offensive_tool" in report["safety_non_claims"]


def test_repo_stats_are_computed():
    stats = repo_stats(".")
    assert stats["python_files"] >= 90
    assert stats["markdown_files"] >= 10
    assert stats["test_functions"] >= 80
    assert stats["runtime_files"] >= 20
