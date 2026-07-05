from pathlib import Path

from acadiar.core.types import RepairPlan, Status
from acadiar.daedalus.reversal import PatchReversalSwitch
from acadiar.runtime.control_plane import run_control_plane
from acadiar.runtime.reversal import PromotionReversalSwitch


def test_promotion_reversal_moves_down_one_safe_tier(tmp_path):
    switch = PromotionReversalSwitch()
    result = switch.reverse(Status.PROMOTION_GATED, "gauntlet_failed")
    assert result["reversal_applied"] is True
    assert result["current_status"] == "PROMOTION_GATED"
    assert result["new_status"] == "RUNTIME_EVIDENCED"
    assert Path(result["receipt"]).exists()


def test_promotion_reversal_can_target_quarantine():
    result = PromotionReversalSwitch().reverse(
        Status.RUNTIME_EVIDENCED,
        "safety_contract_failed",
        target_status=Status.QUARANTINED,
    )
    assert result["new_status"] == "QUARANTINED"


def test_patch_reversal_restores_backup_and_creates_regression(tmp_path):
    target = tmp_path / "module.py"
    target.write_text("before\n", encoding="utf-8")
    switch = PatchReversalSwitch()
    backup = switch.snapshot(str(target))
    target.write_text("after\n", encoding="utf-8")
    plan = RepairPlan(
        problem_id="p1",
        repair_class="bounded_reversible_repair",
        affected_function=str(target),
        proposed_change="change line",
        test_target="tests/test_module.py",
        rollback_route="restore backup",
    )
    regression = tmp_path / "tests" / "test_regression.py"
    result = switch.reverse_patch(plan, "test_failed", backup_path=backup, regression_fixture=str(regression))
    assert result["restore_status"] == "RESTORED_FROM_BACKUP"
    assert target.read_text(encoding="utf-8") == "before\n"
    assert regression.exists()
    assert Path(result["receipt"]).exists()


def test_control_plane_reverses_promotion_when_base_gate_blocks():
    result = run_control_plane()
    assert result["protected_gate_allowed"] is False
    assert result["promotion_reversal"]["reversal_applied"] is True
    assert result["promotion_reversal"]["reason"] == "protected_base_integration_gate_blocked"


def test_control_plane_patch_reversal_demo_writes_receipt():
    result = run_control_plane(reverse_patch_demo=True)
    assert result["patch_reversal"]["reversal_applied"] is True
    assert Path(result["patch_reversal"]["receipt"]).exists()
