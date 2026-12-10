"""Bounded apply→verify cycle for Excel workbooks."""
from __future__ import annotations
from pathlib import Path
from excel_modification_agent import ExcelModificationError, modify_excel_workbook
from excel_test_runner import verify_workbook

MAX_REPAIR_ATTEMPTS = 3

def run_excel_repair_cycle(workspace_path, maintenance_plan, evaluation=None, modification_fn=None):
    modification_fn = modification_fn or modify_excel_workbook
    plan = maintenance_plan.get("maintenance_plan", maintenance_plan)
    workbook_rel = plan.get("workbook")
    attempts = []
    for attempt in range(1, MAX_REPAIR_ATTEMPTS + 1):
        try:
            mod = modification_fn(workspace_path, maintenance_plan, evaluation)
        except ExcelModificationError as exc:
            return {"status": "failed", "reason": f"modification failed: {exc}",
                    "attempts": attempts,
                    "modification": {"status": "failed", "files_modified": []}}
        wb_path = Path(workspace_path) / workbook_rel
        test = verify_workbook(wb_path, plan)
        attempts.append({"attempt": attempt, "modification": mod, "verification": test})
        if test["passed"]:
            return {"status": "success", "attempts": attempts,
                    "modification": mod, "test_history": attempts}
    return {"status": "exhausted", "attempts": attempts,
            "modification": attempts[-1]["modification"] if attempts else {},
            "test_history": attempts}
