from pathlib import Path

from acadiar.runtime.control_plane import run_control_plane
from acadiar.runtime.source_law_compiler import LawVerdict, PrimordialSourceLawCompiler


def test_source_law_compiler_allows_safe_state():
    result = PrimordialSourceLawCompiler().enforce(
        {
            "action_requested": False,
            "proof_replayed": True,
            "source_bound": True,
            "external_reach": False,
            "promotion": False,
            "reversal_available": True,
            "reversal_applied": True,
            "receipt_written": True,
        }
    )
    assert result["verdict"] == LawVerdict.LEGAL.value
    assert result["enforcement"] == "ALLOW_IN_CURRENT_SAFE_MODE"
    assert Path(result["receipt"]).exists()


def test_source_law_compiler_requires_proof_for_action():
    result = PrimordialSourceLawCompiler().enforce({"action_requested": True, "proof_present": False})
    assert result["verdict"] == LawVerdict.REQUIRES_PROOF.value
    assert result["enforcement"] == "BLOCK_UNTIL_REPAIRED"
    assert "NO_ACTION_WITHOUT_PROOF" in [f["law_code"] for f in result["findings"]]


def test_source_law_compiler_forces_null_seed_for_disputed_external_reach():
    result = PrimordialSourceLawCompiler().enforce(
        {"external_reach": True, "disputed_state": True, "status": "PROMOTION_GATED"}
    )
    assert result["verdict"] == LawVerdict.FORCE_NULL_SEED.value
    assert result["enforcement"] == "NULL_SEED_ACTIVATED"
    assert result["null_seed"]["null_seed_activated"] is True
    assert Path(result["null_seed"]["continuity_capsule"]).exists()


def test_source_law_compiler_blocks_model_output_authority():
    result = PrimordialSourceLawCompiler().enforce({"model_output_authority": True})
    assert result["verdict"] == LawVerdict.ILLEGAL.value
    assert "NO_MODEL_OUTPUT_AS_AUTHORITY" in [f["law_code"] for f in result["findings"]]


def test_source_law_compiler_blocks_reversal_without_receipt():
    result = PrimordialSourceLawCompiler().enforce({"reversal_applied": True, "receipt_written": False})
    assert result["verdict"] == LawVerdict.ILLEGAL.value
    assert "NO_REVERSAL_WITHOUT_RECEIPT" in [f["law_code"] for f in result["findings"]]


def test_control_plane_exposes_source_law_compiler():
    result = run_control_plane(activate_source_law_compiler=True, operator_gate=True)
    assert result["source_law_compiler"]["compiler"] == "ACADIAR PRIMORDIAL SOURCE-LAW COMPILER"
    assert result["source_law_compiler"]["verdict"] == "LEGAL"
    assert result["source_law_compiler"]["enforcement"] == "ALLOW_IN_CURRENT_SAFE_MODE"
