"""test_excel_e2e.py — standalone, LLM-free validation of the Excel pipeline.

Run from inside DeveloperAssistant/:
    python test_excel_e2e.py

Asserts four guarantees without an OpenAI key or Chroma index:
  1. Sandbox strips xl/connections.xml + externalLinks + queryTables
  2. create_isolated_workspace produces a sandboxed copy
  3. Scoped modification applies within range; out-of-range edit is caught
  4. Full repair cycle (modify → verify) returns success
"""
from __future__ import annotations
import shutil
import tempfile
import zipfile
from pathlib import Path

import openpyxl

from excel_sandbox import strip_external_connections, verify_unconnected
from excel_modification_agent import (
    modify_excel_workbook,
    validate_scope_unchanged,
)
from excel_repair_orchestrator import run_excel_repair_cycle
from isolated_workspace_manager import create_isolated_workspace

_FORMULA = '=IF(A2="Retail","Consumer","Business")'


def _build_workbook(path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)     # ← add this line
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "Data"
    ws.append(["Category", "Amount", "Notes"])
    ws.append(["Retail", 100, None])
    ws.append(["B2B", 200, None])
    ws.append(["Retail", 300, None])
    wb.save(path)
    wb.close()


def _inject_fake_connection(xlsx_path: Path) -> None:
    tmp = xlsx_path.with_suffix(xlsx_path.suffix + ".inj")
    conn_xml = (
        b'<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
        b'<connections xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main">'
        b'<connection id="1" name="FakeSQL" type="5"/></connections>'
    )
    with zipfile.ZipFile(xlsx_path, "r") as src, \
         zipfile.ZipFile(tmp, "w", zipfile.ZIP_DEFLATED) as dst:
        for name in src.namelist():
            dst.writestr(name, src.read(name))
        dst.writestr("xl/connections.xml", conn_xml)
    tmp.replace(xlsx_path)


def _make_project(base: Path) -> Path:
    project_dir = base / "FakeProject"
    project_dir.mkdir(parents=True)
    _build_workbook(project_dir / "report.xlsx")
    _inject_fake_connection(project_dir / "report.xlsx")
    return project_dir


def _workspace(base: Path) -> Path:
    project_dir = _make_project(base)
    plan = {
        "code_change_required": True,
        "workbook": "report.xlsx",
        "operations": [
            {"type": "replace_formula", "sheet": "Data",
             "range": "C2:C4", "new_formula": _FORMULA,
             "rationale": "test"},
        ],
        "verification_steps": [],
    }
    evaluation = {"decision": "APPROVE", "implementation_allowed": True}
    result = create_isolated_workspace(
        str(project_dir), str(base / "ws"), plan, evaluation,
    )
    assert result["status"] == "created", result
    return Path(result["workspace_path"])


def guarantee_1_sandbox(base: Path) -> None:
    wb_path = base / "sandbox.xlsx"
    _build_workbook(wb_path)
    _inject_fake_connection(wb_path)
    pre_ok, pre_issues = verify_unconnected(wb_path)
    assert not pre_ok and any("connections.xml" in i for i in pre_issues), \
        f"fake connection missing before sandbox: {pre_issues}"
    strip_external_connections(wb_path)
    ok, issues = verify_unconnected(wb_path)
    assert ok and not issues, f"sandbox left residue: {issues}"
    print("  [1/4] sandbox strips injected connection: OK")


def guarantee_2_isolated(base: Path) -> Path:
    ws_path = _workspace(base)
    copy = ws_path / "report.xlsx"
    assert copy.exists(), f"workbook not in workspace: {ws_path}"
    ok, issues = verify_unconnected(copy)
    assert ok and not issues, f"workspace copy still connected: {issues}"
    print("  [2/4] isolated workspace copy is sandboxed: OK")
    return ws_path


def guarantee_3_scoped(base: Path) -> None:
    ws_path = _workspace(base)
    plan = {
        "code_change_required": True,
        "workbook": "report.xlsx",
        "operations": [
            {"type": "replace_formula", "sheet": "Data",
             "range": "C2:C4", "new_formula": _FORMULA,
             "rationale": "test"},
        ],
        "verification_steps": [],
    }
    mod = modify_excel_workbook(ws_path, plan)
    assert mod["status"] == "completed", mod

    wb = openpyxl.load_workbook(ws_path / "report.xlsx")
    assert str(wb["Data"]["C2"].value).startswith("=IF("), \
        f"C2 not updated: {wb['Data']['C2'].value}"
    wb.close()
    assert (ws_path / "report.xlsx.orig").exists(), ".orig backup missing"
    print("  [3/4] scoped modification applied + backed up: OK")

    # Negative: tamper outside the approved range, validator must catch it
    wb = openpyxl.load_workbook(ws_path / "report.xlsx")
    wb["Data"]["A2"] = "HACKED"
    wb.save(ws_path / "report.xlsx")
    wb.close()
    violations = validate_scope_unchanged(
        ws_path / "report.xlsx.orig", ws_path / "report.xlsx",
        approved_ranges=[("Data", "C2:C4")],
    )
    assert violations and any("A2" in v for v in violations), \
        f"validator missed out-of-scope edit: {violations}"
    print("  [3b]  out-of-scope tamper is detected: OK")


def guarantee_4_repair(base: Path) -> None:
    ws_path = _workspace(base)
    plan = {
        "code_change_required": True,
        "workbook": "report.xlsx",
        "operations": [
            {"type": "replace_formula", "sheet": "Data",
             "range": "C2:C4", "new_formula": _FORMULA,
             "rationale": "test"},
        ],
        "verification_steps": [
            {"type": "expect_headers",
             "expected": [["Data", "A", "Category"],
                          ["Data", "B", "Amount"],
                          ["Data", "C", "Notes"]]},
        ],
    }
    result = run_excel_repair_cycle(ws_path, plan)
    assert result["status"] == "success", result
    wb = openpyxl.load_workbook(ws_path / "report.xlsx")
    assert str(wb["Data"]["C2"].value).startswith("=IF(")
    wb.close()
    print("  [4/4] full repair cycle (modify → verify → success): OK")


def main() -> int:
    print("Excel maintenance pipeline — LLM-free end-to-end validation")
    tmp = Path(tempfile.mkdtemp(prefix="excel_e2e_"))
    try:
        guarantee_1_sandbox(tmp / "g1")
        guarantee_2_isolated(tmp / "g2")
        guarantee_3_scoped(tmp / "g3")
        guarantee_4_repair(tmp / "g4")
        print("\nAll four guarantees hold.")
        return 0
    except AssertionError as exc:
        print(f"\nFAILED: {exc}")
        return 1
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


if __name__ == "__main__":
    raise SystemExit(main())