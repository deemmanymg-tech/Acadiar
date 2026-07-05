from acadiar.runtime.maturity import score_acadiar_maturity


def test_maturity_model_scores_all_domains():
    result = score_acadiar_maturity(".")
    domains = {domain["name"]: domain for domain in result["domains"]}
    assert result["acadiar_maturity_model"] == "MAXIMUM_ATTAINABLE_SANDBOX_MATURITY_V1"
    assert result["aggregate_score"] >= 90
    assert "Prototype maturity" in domains
    assert "Production maturity" in domains
    assert "Safety maturity" in domains
    assert "Runtime architecture maturity" in domains
    assert "Deployment maturity" in domains
    assert "Business maturity" in domains
    assert domains["Safety maturity"]["score"] >= 95
    assert domains["Runtime architecture maturity"]["score"] >= 95


def test_maturity_model_preserves_non_claims():
    result = score_acadiar_maturity(".")
    assert "not_real_agi" in result["non_claims"]
    assert "not_external_deletion_weapon" in result["non_claims"]
    assert "not_production_deployed_from_sandbox" in result["non_claims"]
