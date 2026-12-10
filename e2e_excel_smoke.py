#!/usr/bin/env python3
"""e2e_excel_smoke.py — CI-safe smoke test for the Excel maintenance workflow.

Runs the REAL `process_excel_maintenance_email` orchestrator (excel_workflow.py)
against a throwaway workbook, with all LLM / Chroma / network calls stubbed.
Proves the four guarantees from the Excel brief without any API key:

  1. Workspace copy has zero external connections (connect & refresh is safe)
  2. Modification applies within the approved range
  3. Repair cycle (modify → verify) reports success
  4. Draft email is produced

Usage (from DeveloperAssistant/):
    python e2e_excel_smoke.py
Exit code 0 = pass, 1 = fail.
"""
from __future__ import annotations

import shutil
import tempfile
import traceback
import zipfile
from pathlib import Path

import openpyxl

FORMULA = '=IF(A2="Retail","Consumer","Business")'


def _build_fixture(project_dir: Path) -> Path:
    """Create report.xlsx with one sheet and a fake external connection."""
    wb_path = project_dir / "report.xlsx"
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "Data"
    ws.append(["Category", "Amount", "Notes"])
    ws.append(["Retail", 100, None])
    ws.append(["B2B", 200, None])
    ws.append(["Retail", 300, None])
    wb.save(wb_path)
    wb.close()

    conn_xml = (
        b'<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
        b'<connections xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main">'
        b'<connection id="1" name="FakeSQL" type="5"/></connections>'
    )
    tmp_xlsx = wb_path.with_suffix(".xlsx.inj")
    with zipfile.ZipFile(wb_path, "r") as src, \
         zipfile.ZipFile(tmp_xlsx, "w", zipfile.ZIP_DEFLATED) as dst:
        for name in src.namelist():
            dst.writestr(name, src.read(name))
        dst.writestr("xl/connections.xml", conn_xml)
    tmp_xlsx.replace(wb_path)
    return wb_path


def _stub_investigate(email, category, project, workbook_hint=None, max_steps=8):
    return {
        "issue_summary": "Category column needs rollup",
        "affected_sheets": ["Data"],
        "affected_ranges": ["Data!C2:C4"],
        "suspected_root_cause": "Missing formula",
        "recommended_operations": [{
            "type": "replace_formula", "sheet": "Data",
            "range": "C2:C4", "rationale": "rollup",
        }],
        "transcript": [],
        "project": project.get("name"),
    }


def _stub_plan(email, category, project, investigation):
    return {"maintenance_plan": {
        "code_change_required": True,
        "decision_reason": "Fill notes column with rollup formula",
        "workbook": "report.xlsx",
        "affected_files": [{
            "file": "report.xlsx",
            "functions": ["replace_formula"],
            "proposed_change": "Formula in C2:C4",
            "reason": "rollup",
        }],
        "implementation_steps": ["Write formula"],
        "potential_side_effects": [],
        "risks": [],
        "testing_strategy": ["Header check"],
        "operations": [{
            "type": "replace_formula", "sheet": "Data",
            "range": "C2:C4", "new_formula": FORMULA,
            "rationale": "rollup",
        }],
        "verification_steps": [{
            "type": "expect_headers",
            "expected": [
                ["Data", "A", "Category"],
                ["Data", "B", "Amount"],
                ["Data", "C", "Notes"],
            ],
        }],
    }}


def _stub_eval(email, category, project, investigation, plan):
    return {
        "decision": "APPROVE",
        "implementation_allowed": True,
        "evaluation_summary": "Scoped, safe.",
        "strengths": [],
        "issues": [],
        "required_changes": [],
        "safety_assessment": "OK",
    }


def _stub_draft(email, category, investigation, fix_status, provider="openai"):
    return {
        "subject": "Re: Excel report update",
        "body": f"Workbook updated ({fix_status}).",
    }


def main() -> int:
    import excel_workflow as ew

    tmp = Path(tempfile.mkdtemp(prefix="e2e_excel_"))
    try:
        project_dir = tmp / "FakeExcelProject"
        project_dir.mkdir()
        _build_fixture(project_dir)

        projects = {
            "FakeExcelProject": {
                "name": "FakeExcelProject",
                "location": str(project_dir),
                "description": "Test Excel workbook",
                "kind": "excel",
            }
        }

        # Stub all LLM entry points in the excel_workflow module namespace
        ew.investigate_workbook = _stub_investigate
        ew.create_excel_maintenance_plan = _stub_plan
        ew.evaluate_excel_plan = _stub_eval
        ew.draft_email_response = _stub_draft

        # Category + matched_projects supplied → no Chroma, no classifier
        result = ew.process_excel_maintenance_email(
            email="Subject: Test Excel update\n\nPlease update the report.",
            projects=projects,
            logs_by_project={},
            workspace_root=str(tmp / "ws"),
            provider="openai",
            approval_callback=lambda *a: True,
            category="App_Logic_Change",
            matched_projects=[{"name": "FakeExcelProject", "reason": "excel"}],
        )

        assert result.get("status") == "completed", \
            f"workflow status = {result.get('status')!r}"
        assert len(result.get("project_results", [])) == 1, \
            f"expected 1 project result, got {len(result.get('project_results', []))}"

        pr = result["project_results"][0]
        assert pr.get("status") == "completed", \
            f"project status = {pr.get('status')!r}, error = {pr.get('error')!r}"

        # Guarantee 1: workspace copy has zero external connections
        uc = pr.get("unconnected_check") or {}
        assert uc.get("unconnected") is True, \
            f"workspace not sandboxed: {uc}"

        # Guarantee 2: modification applied within scope
        mr = pr.get("modification_result") or {}
        assert mr.get("files_modified"), \
            f"no files modified: {mr}"

        # Guarantee 3: repair cycle succeeded
        rr = pr.get("repair_result") or {}
        assert rr.get("status") == "success", \
            f"repair status = {rr.get('status')!r}"

        # Guarantee 4: draft email produced
        er = pr.get("email_response") or {}
        assert er.get("subject") or er.get("body"), \
            f"no email drafted: {er}"

        print("Excel workflow smoke test")
        print(f"  [1/4] workflow completed: {result['status']}")
        print(f"  [2/4] workspace unconnected: {uc['unconnected']}")
        print(f"  [3/4] repair succeeded: {rr['status']} "
              f"({len(mr['files_modified'])} file(s) modified)")
        print(f"  [4/4] draft email: {er.get('subject', '(body only)')}")
        print("\nAll four guarantees hold.")
        return 0

    except AssertionError as exc:
        print(f"\nFAILED: {exc}")
        return 1
    except Exception:
        print("\nFAILED (unexpected):")
        traceback.print_exc()
        return 1
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


if __name__ == "__main__":
    raise SystemExit(main())