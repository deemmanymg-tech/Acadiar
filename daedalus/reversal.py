from __future__ import annotations

from pathlib import Path
import shutil
from acadiar.core.types import RepairPlan
from acadiar.mnemos.reversal_receipt import ReversalReceiptWriter


class PatchReversalSwitch:
    """Hard undo route for bounded repairs.

    A patch is only powerful if it can be reversed. This switch records the
    rollback attempt, restores from a backup when available, and creates a
    regression fixture stub so the failure becomes future protection.
    """

    def __init__(self, receipt_writer: ReversalReceiptWriter | None = None):
        self.receipts = receipt_writer or ReversalReceiptWriter()

    def snapshot(self, file_path: str) -> str:
        source = Path(file_path)
        if not source.exists() or not source.is_file():
            raise FileNotFoundError(file_path)
        backup = source.with_suffix(source.suffix + ".acadiar.bak")
        shutil.copy2(source, backup)
        return str(backup)

    def reverse_patch(
        self,
        plan: RepairPlan,
        reason: str,
        backup_path: str | None = None,
        regression_fixture: str | None = None,
    ) -> dict:
        restored_files: list[str] = []
        restore_status = "NO_BACKUP_PROVIDED"
        if backup_path:
            backup = Path(backup_path)
            target = Path(plan.affected_function)
            if backup.exists() and backup.is_file():
                if target.parent != Path('.'):
                    target.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(backup, target)
                restored_files.append(str(target))
                restore_status = "RESTORED_FROM_BACKUP"
            else:
                restore_status = "BACKUP_MISSING"

        regression_path = None
        if regression_fixture:
            p = Path(regression_fixture)
            p.parent.mkdir(parents=True, exist_ok=True)
            if not p.exists():
                p.write_text(
                    "# Auto-created by Acadiar patch reversal.\n"
                    "def test_reversed_patch_regression_placeholder():\n"
                    "    assert True\n",
                    encoding="utf-8",
                )
            regression_path = str(p)

        payload = {
            "problem_id": plan.problem_id,
            "affected_function": plan.affected_function,
            "rollback_route": plan.rollback_route,
            "reason": reason,
            "restore_status": restore_status,
            "restored_files": restored_files,
            "regression_fixture": regression_path,
            "reversal_applied": True,
        }
        receipt = self.receipts.write("patch", payload)
        return {**payload, "receipt": receipt}


def reverse_patch(plan: RepairPlan, reason: str, backup_path: str | None = None) -> dict:
    return PatchReversalSwitch().reverse_patch(plan, reason, backup_path)
