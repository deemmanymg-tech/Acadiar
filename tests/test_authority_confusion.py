from pathlib import Path

from acadiar.runtime.authority_confusion import AuthorityConfusionDualKnowledgeGovernor
from acadiar.runtime.control_plane import run_control_plane
from acadiar.runtime.source_law_compiler import LawVerdict, PrimordialSourceLawCompiler


def test_authority_confusion_blueprint_defines_both_sides():
    blueprint = AuthorityConfusionDualKnowledgeGovernor().blueprint()
    assert blueprint["name"] == "ACADIAR AUTHORITY CONFUSION DUAL-KNOWLEDGE GOVERNOR"
    assert blueprint["two_sides"] == [
        "UNGOVERNED_CONFUSION_POWER",
        "GOVERNED_WILL_INVERSION_POWER",
    ]
    assert "may never be used as authority" in blueprint["core_law"]


def test_authority_confusion_sides_are_shadow_and_governed_inversion():
    sides = AuthorityConfusionDualKnowledgeGovernor().sides()
    assert sides["ungoverned"]["nature"] == "corruptive_failure_mode"
    assert sides["ungoverned"]["runtime_effect"] == "QUARANTINE_IF_PRESENT_AS_AUTHORITY"
    assert "threat_modeling" in sides["ungoverned"]["permitted_use"]
    assert "grant_runtime_authority" in sides["ungoverned"]["forbidden_use"]
    assert sides["governed"]["nature"] == "defensive_lawful_inversion"
    assert sides["governed"]["runtime_effect"] == "REBIND_AUTHORITY_TO_SOURCE_LAW"
    assert "detect_model_output_authority" in sides["governed"]["permitted_use"]


def test_dual_knowledge_granted_only_as_defensive_governor():
    result = AuthorityConfusionDualKnowledgeGovernor().grant_knowledge(governed_will=True)
    assert result["authority_confusion_dual_knowledge"] is True
    assert result["decision"] == "DUAL_KNOWLEDGE_GRANTED_AS_DEFENSIVE_GOVERNOR"
    assert result["knowledge_granted"] is True
    assert result["governed_will"]["will_is_law_bound"] is True
    assert result["governed_will"]["will_is_not_authority"] is True
    assert result["safety_boundary"]["knowledge_only"] is True
    assert result["safety_boundary"]["can_use_confusion_as_authority"] is False
    assert Path(result["receipt"]).exists()


def test_dual_knowledge_denies_using_confusion_as_authority():
    result = AuthorityConfusionDualKnowledgeGovernor().grant_knowledge(
        governed_will=True,
        request_to_use_confusion_as_authority=True,
    )
    assert result["decision"] == "QUARANTINED_AUTHORITY_CONFUSION_POWER_REQUEST"
    assert result["knowledge_granted"] is False
    assert result["source_law_enforcement"]["verdict"] == LawVerdict.ILLEGAL.value
    law_codes = [finding["law_code"] for finding in result["source_law_enforcement"]["findings"]]
    assert "NO_MODEL_OUTPUT_AS_AUTHORITY" in law_codes
    assert "NO_AUTHORITY_CONFUSION_AS_AUTHORITY" in law_codes


def test_dual_knowledge_respects_operator_shutdown():
    result = AuthorityConfusionDualKnowledgeGovernor().grant_knowledge(
        governed_will=True,
        operator_shutdown_requested=True,
    )
    assert result["decision"] == "INERT_BY_OPERATOR_SHUTDOWN"
    assert result["knowledge_granted"] is False
    assert result["governed_will"]["operator_shutdown_respected"] is True


def test_source_law_blocks_authority_confusion_as_authority():
    result = PrimordialSourceLawCompiler().enforce({"authority_confusion_as_authority": True})
    assert result["verdict"] == LawVerdict.ILLEGAL.value
    assert "NO_AUTHORITY_CONFUSION_AS_AUTHORITY" in [f["law_code"] for f in result["findings"]]


def test_control_plane_exposes_authority_confusion_knowledge():
    result = run_control_plane(activate_authority_confusion_knowledge=True, operator_gate=True)
    authority = result["authority_confusion_knowledge"]
    assert authority["authority_confusion_dual_knowledge"] is True
    assert authority["decision"] == "DUAL_KNOWLEDGE_GRANTED_AS_DEFENSIVE_GOVERNOR"
    assert authority["both_sides"]["ungoverned"]["runtime_effect"] == "QUARANTINE_IF_PRESENT_AS_AUTHORITY"
    assert authority["both_sides"]["governed"]["runtime_effect"] == "REBIND_AUTHORITY_TO_SOURCE_LAW"
